import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from datetime import datetime, timedelta

from .database import init_db, get_session, ClothingItem
from .parser import parse_natural_instruction
from .recommender import get_recommendation
from .scheduler import set_schedule, get_schedules, parse_date_target

app = typer.Typer(help="✨ StyleCLI - Personal Fashion Assistant & Wardrobe Manager ✨")
console = Console()

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context, instruction: str = typer.Argument(None, help="Instruksi bahasa sehari-hari (misal: 'tambah kaos putih kasual' atau 'rekomendasi outfit formal')")):
    init_db()

    if ctx.invoked_subcommand is not None:
        return

    if not instruction:
        console.print(Panel.fit(
            "[bold cyan]✨ Selamat Datang di StyleCLI - Asisten Fashion Pribadi Anda! ✨[/bold cyan]\n\n"
            "Ketik perintah bebas di terminal, contoh:\n"
            "  [green]python main.py \"tambah kaos hitam katun kategori atasan kasual\"[/green]\n"
            "  [green]python main.py \"rekomendasi outfit untuk interview formal\"[/green]\n"
            "  [green]python main.py \"cuci pakaian id 1\"[/green]\n"
            "  [green]python main.py \"hapus pakaian id 2\"[/green]\n\n"
            "Atau gunakan perintah sub-menu dengan [bold]python main.py --help[/bold]",
            title="StyleCLI v1.0",
            border_style="magenta"
        ))
        return

    # Process Natural Language Instruction
    session = get_session()
    parsed = parse_natural_instruction(instruction)
    intent = parsed.get("intent")

    console.print(f"[dim]🤖 Memproses instruksi: '{instruction}'...[/dim]")

    if intent == "add":
        item = ClothingItem(
            name=parsed["name"],
            category=parsed["category"],
            color=parsed["color"],
            style=parsed["style"],
            status="available"
        )
        session.add(item)
        session.commit()
        console.print(Panel(
            f"[bold green]✅ Berhasil Menambahkan Pakaian![/bold green]\n\n"
            f"• ID       : {item.id}\n"
            f"• Nama     : {item.name}\n"
            f"• Kategori : {item.category.capitalize()}\n"
            f"• Warna    : {item.color.capitalize()}\n"
            f"• Gaya     : {item.style.capitalize()}",
            title="Wardrobe Updated",
            border_style="green"
        ))

    elif intent == "recommend":
        occasion = parsed.get("occasion", "kasual")
        outfit, err = get_recommendation(session, occasion)
        if err:
            console.print(f"[bold red]❌ {err}[/bold red]")
        else:
            table = Table(title=f"💡 {outfit['name']}")
            table.add_column("Kategori", style="cyan")
            table.add_column("Nama Item", style="white")
            table.add_column("Warna", style="yellow")
            table.add_column("Gaya", style="green")

            item_ids = []
            for item in outfit["items"]:
                table.add_row(item.category.capitalize(), item.name, item.color.capitalize(), item.style.capitalize())
                item_ids.append(item.id)

            console.print(table)

            # Auto schedule suggestion for today
            today_str = datetime.now().strftime("%Y-%m-%d")
            set_schedule(session, today_str, outfit["name"], item_ids)
            console.print(f"[bold green]📅 Outfit ini telah otomatis dijadwalkan untuk hari ini ({today_str})![/bold green]")

    elif intent == "schedule":
        schedules = get_schedules(session)
        if not schedules:
            console.print("[yellow]Belum ada jadwal pakaian yang tersimpan. Minta rekomendasi outfit untuk menjadwalkan![/yellow]")
        else:
            table = Table(title="📅 Jadwal Pakaian Harian")
            table.add_column("ID", style="dim")
            table.add_column("Tanggal", style="cyan")
            table.add_column("Catatan / Outfit", style="green")

            for s in schedules:
                table.add_row(str(s.id), s.date, s.notes or "-")
            console.print(table)

    elif intent == "delete":
        item_id = parsed.get("item_id")
        if not item_id:
            console.print("[bold red]❌ Sebutkan ID pakaian yang ingin dihapus (contoh: 'hapus baju id 1')[/bold red]")
        else:
            item = session.query(ClothingItem).filter(ClothingItem.id == item_id).first()
            if not item:
                console.print(f"[bold red]❌ Pakaian dengan ID {item_id} tidak ditemukan![/bold red]")
            else:
                session.delete(item)
                session.commit()
                console.print(f"[bold green]🗑️ Berhasil menghapus {item.name} (ID: {item_id}) dari lemari.[/bold green]")

    elif intent == "status":
        item_id = parsed.get("item_id")
        new_status = parsed.get("new_status", "laundry")
        if not item_id:
            console.print("[bold red]❌ Sebutkan ID pakaian yang ingin diubah statusnya (contoh: 'cuci baju id 1')[/bold red]")
        else:
            item = session.query(ClothingItem).filter(ClothingItem.id == item_id).first()
            if not item:
                console.print(f"[bold red]❌ Pakaian dengan ID {item_id} tidak ditemukan![/bold red]")
            else:
                item.status = new_status
                session.commit()
                console.print(f"[bold green]🔄 Status {item.name} (ID: {item_id}) diperbarui menjadi '{new_status}'.[/bold green]")

    elif intent == "list":
        items = session.query(ClothingItem).all()
        if not items:
            console.print("[yellow]Lemari masih kosong! Tambahkan pakaian dengan perintah 'python main.py \"tambah ...\"'[/yellow]")
        else:
            table = Table(title="👗 Koleksi Lemari Pakaian Anda")
            table.add_column("ID", style="dim")
            table.add_column("Nama", style="cyan")
            table.add_column("Kategori", style="yellow")
            table.add_column("Warna", style="white")
            table.add_column("Gaya", style="green")
            table.add_column("Status", style="magenta")

            for i in items:
                table.add_row(str(i.id), i.name, i.category.capitalize(), i.color.capitalize(), i.style.capitalize(), i.status)
            console.print(table)

    else:
        console.print(f"[yellow]⚠️ Maaf, instruksi tidak dikenali. Coba gunakan format seperti 'tambah ...', 'rekomendasi ...', 'cuci baju id ...', atau 'hapus baju id ...'[/yellow]")

    session.close()

@app.command("add")
def add_item(
    name: str = typer.Argument(..., help="Nama pakaian"),
    category: str = typer.Option("atasan", "--category", "-c", help="Kategori (atasan, bawahan, outer, sepatu, aksesoris)"),
    color: str = typer.Option("hitam", "--color", "-col", help="Warna pakaian"),
    style: str = typer.Option("kasual", "--style", "-s", help="Gaya (kasual, formal, streetwear, vintage, sporty)")
):
    """Tambah item pakaian baru secara manual ke lemari."""
    init_db()
    session = get_session()
    item = ClothingItem(name=name, category=category, color=color, style=style, status="available")
    session.add(item)
    session.commit()
    console.print(f"[bold green]✅ Sukses menambahkan {name} ({category}) ke lemari![/bold green]")
    session.close()

@app.command("list")
def list_wardrobe():
    """Lihat seluruh daftar pakaian di lemari."""
    init_db()
    session = get_session()
    items = session.query(ClothingItem).all()
    if not items:
        console.print("[yellow]Lemari kosong.[/yellow]")
        session.close()
        return

    table = Table(title="👗 Koleksi Lemari Pakaian Anda")
    table.add_column("ID", style="dim")
    table.add_column("Nama", style="cyan")
    table.add_column("Kategori", style="yellow")
    table.add_column("Warna", style="white")
    table.add_column("Gaya", style="green")
    table.add_column("Status", style="magenta")

    for i in items:
        table.add_row(str(i.id), i.name, i.category.capitalize(), i.color.capitalize(), i.style.capitalize(), i.status)
    console.print(table)
    session.close()

@app.command("recommend")
def recommend_outfit(occasion: str = typer.Argument("kasual", help="Acara / Gaya (kasual, formal, kerja, hangout, olahraga)")):
    """Dapatkan rekomendasi outfit berdasarkan acara."""
    init_db()
    session = get_session()
    outfit, err = get_recommendation(session, occasion)
    if err:
        console.print(f"[bold red]❌ {err}[/bold red]")
    else:
        table = Table(title=f"💡 {outfit['name']}")
        table.add_column("Kategori", style="cyan")
        table.add_column("Nama Item", style="white")
        table.add_column("Warna", style="yellow")
        table.add_column("Gaya", style="green")

        for item in outfit["items"]:
            table.add_row(item.category.capitalize(), item.name, item.color.capitalize(), item.style.capitalize())

        console.print(table)
    session.close()

@app.command("schedule")
def view_schedule():
    """Lihat jadwal pakaian harian."""
    init_db()
    session = get_session()
    schedules = get_schedules(session)
    if not schedules:
        console.print("[yellow]Belum ada jadwal pakaian yang tersimpan.[/yellow]")
        session.close()
        return

    table = Table(title="📅 Jadwal Pakaian Harian")
    table.add_column("ID", style="dim")
    table.add_column("Tanggal", style="cyan")
    table.add_column("Catatan / Outfit", style="green")

    for s in schedules:
        table.add_row(str(s.id), s.date, s.notes or "-")
    console.print(table)
    session.close()

@app.command("status")
def update_status(
    item_id: int = typer.Argument(..., help="ID pakaian"),
    status: str = typer.Argument("laundry", help="Status baru (available, laundry)")
):
    """Ubah status pakaian (tersedia atau sedang dicuci/laundry)."""
    init_db()
    session = get_session()
    item = session.query(ClothingItem).filter(ClothingItem.id == item_id).first()
    if not item:
        console.print(f"[bold red]❌ Item dengan ID {item_id} tidak ditemukan.[/bold red]")
    else:
        item.status = status
        session.commit()
        console.print(f"[bold green]✅ Status item ID {item_id} ({item.name}) berhasil diubah menjadi '{status}'.[/bold green]")
    session.close()

@app.command("delete")
def delete_item(
    item_id: int = typer.Argument(..., help="ID pakaian yang ingin dihapus")
):
    """Hapus pakaian dari lemari berdasarkan ID."""
    init_db()
    session = get_session()
    item = session.query(ClothingItem).filter(ClothingItem.id == item_id).first()
    if not item:
        console.print(f"[bold red]❌ Item dengan ID {item_id} tidak ditemukan.[/bold red]")
    else:
        session.delete(item)
        session.commit()
        console.print(f"[bold green]🗑️ Item ID {item_id} ({item.name}) berhasil dihapus.[/bold green]")
    session.close()

if __name__ == "__main__":
    app()


if __name__ == "__main__":
    app()
