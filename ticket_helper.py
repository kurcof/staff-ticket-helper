import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)
tickets = {}
ticket_counter = 0


@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user} (ID: {bot.user.id})")


@bot.command(name="ticket")
async def abrir_ticket(ctx, *, asunto: str = "Consulta general"):
    """Crea un ticket numerado y registra el asunto."""
    global ticket_counter
    ticket_counter += 1
    ticket_id = ticket_counter

    tickets[ticket_id] = {
        "autor": ctx.author.id,
        "asunto": asunto,
        "estado": "Abierto",
        "staff": None,
    }

    await ctx.send(
        f"🎫 **Ticket #{ticket_id}** creado por {ctx.author.mention}\n"
        f"**Asunto:** {asunto}\n"
        f"**Estado:** Abierto"
    )


@bot.command(name="claim")
@commands.has_permissions(manage_messages=True)
async def reclamar_ticket(ctx, ticket_id: int):
    """Asigna un ticket abierto a un miembro del staff."""
    ticket = tickets.get(ticket_id)
    if not ticket:
        await ctx.send(f"❌ No existe el ticket #{ticket_id}.")
        return
    if ticket["estado"] == "Cerrado":
        await ctx.send(f"⚠️ El ticket #{ticket_id} ya está cerrado.")
        return

    ticket["staff"] = ctx.author.id
    ticket["estado"] = "En atención"
    await ctx.send(f"🛠️ {ctx.author.mention} reclamó el **Ticket #{ticket_id}**.")


@bot.command(name="close")
@commands.has_permissions(manage_messages=True)
async def cerrar_ticket(ctx, ticket_id: int, *, motivo: str = "Resuelto"):
    """Marca un ticket como cerrado con un motivo opcional."""
    ticket = tickets.get(ticket_id)
    if not ticket:
        await ctx.send(f"❌ No existe el ticket #{ticket_id}.")
        return

    ticket["estado"] = "Cerrado"
    await ctx.send(
        f"🔒 **Ticket #{ticket_id}** cerrado por {ctx.author.mention}\n"
        f"**Motivo:** {motivo}"
    )


if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("Falta DISCORD_TOKEN en el archivo .env")
    bot.run(TOKEN)
