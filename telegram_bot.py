import json
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters
import threading
import time
import os
from bot import BlazeDoubleBot

# Configuração do logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TelegramBlazeController:
    def __init__(self, token):
        self.token = token
        self.blaze_bot = None
        self.blaze_thread = None
        self.is_running = False
        self.config_file = 'config.json'
        self.load_config()
        
    def load_config(self):
        """Carrega configurações do arquivo config.json"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            self.config = {
                "gabrielsteinhaus345@gmail.com": "gabrielsteinhaus345@gmail.com",
                "Lizidario1.": "Lizidario1.",
                "bet_amount": 0.01,
                "stop_loss_ratio": 0.5,
                "stop_win_ratio": 2.0,
                "wait_after_bet": 150,
                "martingale": 2,
                "headless": True,
                "language": "pt",
                "strategies": {
                    "red": [
                        ["B", "R", "B", "R", "B"],
                        ["B", "B", "B", "B"],
                        ["R", "B", "B", "B"]
                    ],
                    "black": [
                        ["R", "B", "R", "B", "R", "B", "R"],
                        ["R", "R", "R", "R", "R"]
                    ]
                }
            }
            self.save_config()
    
    def save_config(self):
        """Salva configurações no arquivo config.json"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=4)
    
    def get_status_emoji(self):
        """Retorna emoji baseado no status do bot"""
        return "🟢" if self.is_running else "🔴"
    
    def get_balance_emoji(self, balance):
        """Retorna emoji baseado no saldo"""
        if balance > 100:
            return "💰"
        elif balance > 50:
            return "💵"
        elif balance > 10:
            return "💸"
        else:
            return "💳"

# Instância global do controlador
controller = TelegramBlazeController("6315444573:AAGYNFXcd8XxKrLN5UXmC7NqWiaIsKw0NUA")

def start(update, context):
    """Comando /start"""
    user = update.effective_user
    welcome_message = f"""
🤖 **Blaze Double Bot Controller**

Olá {user.first_name}! Bem-vindo ao controlador do bot da Blaze.

**Status:** {controller.get_status_emoji()} {'Ativo' if controller.is_running else 'Inativo'}

**Comandos disponíveis:**
/start - Iniciar o bot
/status - Ver status detalhado
/config - Configurar parâmetros
/start_bot - Iniciar o bot da Blaze
/stop_bot - Parar o bot da Blaze
/balance - Ver saldo atual
/help - Ajuda

Use os botões abaixo para controle rápido:
    """
    
    keyboard = [
        [InlineKeyboardButton("📊 Status", callback_data="status"),
         InlineKeyboardButton("⚙️ Config", callback_data="config")],
        [InlineKeyboardButton("▶️ Iniciar Bot", callback_data="start_bot"),
         InlineKeyboardButton("⏹️ Parar Bot", callback_data="stop_bot")],
        [InlineKeyboardButton("💰 Saldo", callback_data="balance"),
         InlineKeyboardButton("❓ Ajuda", callback_data="help")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(welcome_message, parse_mode='Markdown', reply_markup=reply_markup)

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /status"""
    status_emoji = controller.get_status_emoji()
    status_text = "🟢 **ATIVO**" if controller.is_running else "🔴 **INATIVO**"
    
    # Tenta obter saldo se o bot estiver rodando
    balance_info = "N/A"
    if controller.blaze_bot:
        try:
            balance = controller.blaze_bot.get_balance()
            balance_emoji = controller.get_balance_emoji(balance)
            balance_info = f"{balance_emoji} ${balance:.2f}"
        except:
            balance_info = "❌ Erro ao obter saldo"
    
    status_message = f"""
📊 **Status do Sistema**

**Bot da Blaze:** {status_text}

**Configurações atuais:**
💰 Valor da aposta: ${controller.config['bet_amount']}
📉 Stop Loss: {controller.config['stop_loss_ratio']*100}%
📈 Stop Win: {controller.config['stop_win_ratio']*100}%
⏱️ Tempo entre apostas: {controller.config['wait_after_bet']}s
🎯 Martingale: {controller.config['martingale']}x
🤖 Modo headless: {'Sim' if controller.config['headless'] else 'Não'}

**Saldo atual:** {balance_info}

**Última atualização:** {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
    """
    
    await update.message.reply_text(status_message, parse_mode='Markdown')

async def config(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /config"""
    config_message = f"""
⚙️ **Configurações Atuais**

💰 **Valor da aposta:** ${controller.config['bet_amount']}
📉 **Stop Loss:** {controller.config['stop_loss_ratio']*100}%
📈 **Stop Win:** {controller.config['stop_win_ratio']*100}%
⏱️ **Tempo entre apostas:** {controller.config['wait_after_bet']}s
🎯 **Martingale:** {controller.config['martingale']}x
🤖 **Modo headless:** {'Sim' if controller.config['headless'] else 'Não'}
🌐 **Idioma:** {controller.config['language']}

**Estratégias configuradas:**
🔴 **Vermelho:** {len(controller.config['strategies']['red'])} sequências
⚫ **Preto:** {len(controller.config['strategies']['black'])} sequências

Para alterar configurações, use:
/config_bet - Alterar valor da aposta
/config_stop - Alterar stop loss/win
/config_martingale - Alterar martingale
    """
    
    keyboard = [
        [InlineKeyboardButton("💰 Valor da Aposta", callback_data="config_bet")],
        [InlineKeyboardButton("📊 Stop Loss/Win", callback_data="config_stop")],
        [InlineKeyboardButton("🎯 Martingale", callback_data="config_martingale")],
        [InlineKeyboardButton("⏱️ Tempo entre Apostas", callback_data="config_wait")],
        [InlineKeyboardButton("🤖 Modo Headless", callback_data="config_headless")],
        [InlineKeyboardButton("🔙 Voltar", callback_data="main_menu")]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(config_message, parse_mode='Markdown', reply_markup=reply_markup)

async def start_bot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inicia o bot da Blaze"""
    if controller.is_running:
        await update.message.reply_text("⚠️ O bot da Blaze já está rodando!")
        return
    
    try:
        await update.message.reply_text("🚀 Iniciando bot da Blaze...")
        
        # Inicia o bot em uma thread separada
        controller.blaze_bot = BlazeDoubleBot(controller.config)
        controller.blaze_thread = threading.Thread(target=controller.blaze_bot.run)
        controller.blaze_thread.daemon = True
        controller.blaze_thread.start()
        controller.is_running = True
        
        await update.message.reply_text("✅ Bot da Blaze iniciado com sucesso!")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Erro ao iniciar bot: {str(e)}")

async def stop_bot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Para o bot da Blaze"""
    if not controller.is_running:
        await update.message.reply_text("⚠️ O bot da Blaze não está rodando!")
        return
    
    try:
        await update.message.reply_text("🛑 Parando bot da Blaze...")
        
        if controller.blaze_bot:
            controller.blaze_bot.close_driver()
        controller.is_running = False
        
        await update.message.reply_text("✅ Bot da Blaze parado com sucesso!")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Erro ao parar bot: {str(e)}")

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mostra saldo atual"""
    if not controller.is_running or not controller.blaze_bot:
        await update.message.reply_text("⚠️ Bot não está rodando. Use /start_bot primeiro.")
        return
    
    try:
        balance = controller.blaze_bot.get_balance()
        balance_emoji = controller.get_balance_emoji(balance)
        
        balance_message = f"""
💰 **Saldo Atual**

{balance_emoji} **${balance:.2f}**

**Última atualização:** {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
        """
        
        await update.message.reply_text(balance_message, parse_mode='Markdown')
        
    except Exception as e:
        await update.message.reply_text(f"❌ Erro ao obter saldo: {str(e)}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /help"""
    help_message = """
❓ **Ajuda - Blaze Double Bot Controller**

**Comandos disponíveis:**

/start - Iniciar o controlador
/status - Ver status detalhado do sistema
/config - Configurar parâmetros do bot
/start_bot - Iniciar o bot da Blaze
/stop_bot - Parar o bot da Blaze
/balance - Ver saldo atual
/help - Mostrar esta ajuda

**Configurações que podem ser alteradas:**
💰 Valor da aposta
📊 Stop Loss e Stop Win
🎯 Número de martingales
⏱️ Tempo entre apostas
🤖 Modo headless

**Estratégias:**
O bot usa sequências de cores para decidir quando apostar:
🔴 Vermelho: Após sequências específicas de preto
⚫ Preto: Após sequências específicas de vermelho

**Segurança:**
- Stop Loss: Para o bot se perder muito
- Stop Win: Para o bot se ganhar muito
- Martingale: Dobra a aposta após perdas (use com cuidado)

Para suporte, entre em contato com o desenvolvedor.
    """
    
    await update.message.reply_text(help_message, parse_mode='Markdown')

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manipula cliques nos botões inline"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "status":
        await query.edit_message_text("📊 **Status do Sistema**\n\n" + 
                                    f"**Bot da Blaze:** {controller.get_status_emoji()} {'Ativo' if controller.is_running else 'Inativo'}\n" +
                                    f"**Última atualização:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
                                    parse_mode='Markdown')
    
    elif query.data == "config":
        await config(update, context)
    
    elif query.data == "start_bot":
        await start_bot(update, context)
    
    elif query.data == "stop_bot":
        await stop_bot(update, context)
    
    elif query.data == "balance":
        await balance(update, context)
    
    elif query.data == "help":
        await help_command(update, context)
    
    elif query.data == "main_menu":
        await start(update, context)

def main():
    """Função principal para iniciar o bot do Telegram"""
    print("🤖 Iniciando Blaze Double Bot Controller...")
    print(f"📱 Token: {controller.token[:10]}...")
    
    # Cria a aplicação
    application = Application.builder().token(controller.token).build()
    
    # Adiciona handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("status", status))
    application.add_handler(CommandHandler("config", config))
    application.add_handler(CommandHandler("start_bot", start_bot))
    application.add_handler(CommandHandler("stop_bot", stop_bot))
    application.add_handler(CommandHandler("balance", balance))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Inicia o bot
    print("✅ Bot do Telegram iniciado!")
    print("📋 Comandos disponíveis: /start, /status, /config, /start_bot, /stop_bot, /balance, /help")
    print("🔗 Envie /start para o bot no Telegram para começar")
    
    application.run_polling()

if __name__ == "__main__":
    main()
