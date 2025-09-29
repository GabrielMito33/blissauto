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
                        ["P", "V", "P", "V", "P"],
                        ["P", "P", "P", "P"],
                        ["V", "P", "P", "P"]
                    ],
                    "black": [
                        ["V", "P", "V", "P", "V", "P", "V"],
                        ["V", "V", "V", "V", "V"]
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
    update.message.reply_text(welcome_message, parse_mode='Markdown', reply_markup=reply_markup)

def status(update, context):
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
    
    update.message.reply_text(status_message, parse_mode='Markdown')

def config(update, context):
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

Para alterar configurações, edite o arquivo config.json
    """
    
    update.message.reply_text(config_message, parse_mode='Markdown')

def start_bot(update, context):
    """Inicia o bot da Blaze"""
    if controller.is_running:
        update.message.reply_text("⚠️ O bot da Blaze já está rodando!")
        return
    
    try:
        update.message.reply_text("🚀 Iniciando bot da Blaze...")
        
        # Inicia o bot em uma thread separada
        controller.blaze_bot = BlazeDoubleBot(controller.config)
        controller.blaze_thread = threading.Thread(target=controller.blaze_bot.run)
        controller.blaze_thread.daemon = True
        controller.blaze_thread.start()
        controller.is_running = True
        
        update.message.reply_text("✅ Bot da Blaze iniciado com sucesso!")
        
    except Exception as e:
        update.message.reply_text(f"❌ Erro ao iniciar bot: {str(e)}")

def stop_bot(update, context):
    """Para o bot da Blaze"""
    if not controller.is_running:
        update.message.reply_text("⚠️ O bot da Blaze não está rodando!")
        return
    
    try:
        update.message.reply_text("🛑 Parando bot da Blaze...")
        
        if controller.blaze_bot:
            controller.blaze_bot.close_driver()
        controller.is_running = False
        
        update.message.reply_text("✅ Bot da Blaze parado com sucesso!")
        
    except Exception as e:
        update.message.reply_text(f"❌ Erro ao parar bot: {str(e)}")

def balance(update, context):
    """Mostra saldo atual"""
    if not controller.is_running or not controller.blaze_bot:
        update.message.reply_text("⚠️ Bot não está rodando. Use /start_bot primeiro.")
        return
    
    try:
        balance = controller.blaze_bot.get_balance()
        balance_emoji = controller.get_balance_emoji(balance)
        
        balance_message = f"""
💰 **Saldo Atual**

{balance_emoji} **${balance:.2f}**

**Última atualização:** {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
        """
        
        update.message.reply_text(balance_message, parse_mode='Markdown')
        
    except Exception as e:
        update.message.reply_text(f"❌ Erro ao obter saldo: {str(e)}")

def help_command(update, context):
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
🔴 Vermelho (V): Após sequências específicas de preto
⚫ Preto (P): Após sequências específicas de vermelho
⚪ Branco (B): Cores neutras que não afetam as estratégias

**Notação das cores:**
- V = Vermelho (Red)
- P = Preto (Black)  
- B = Branco (White)

**Segurança:**
- Stop Loss: Para o bot se perder muito
- Stop Win: Para o bot se ganhar muito
- Martingale: Dobra a aposta após perdas (use com cuidado)

Para suporte, entre em contato com o desenvolvedor.
    """
    
    update.message.reply_text(help_message, parse_mode='Markdown')

def button_callback(update, context):
    """Manipula cliques nos botões inline"""
    query = update.callback_query
    query.answer()
    
    if query.data == "status":
        query.edit_message_text("📊 **Status do Sistema**\n\n" + 
                                    f"**Bot da Blaze:** {controller.get_status_emoji()} {'Ativo' if controller.is_running else 'Inativo'}\n" +
                                    f"**Última atualização:** {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
                                    parse_mode='Markdown')
    
    elif query.data == "config":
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

Para alterar configurações, edite o arquivo config.json
        """
        query.edit_message_text(config_message, parse_mode='Markdown')
    
    elif query.data == "start_bot":
        if controller.is_running:
            query.edit_message_text("⚠️ O bot da Blaze já está rodando!")
            return
        
        try:
            query.edit_message_text("🚀 Iniciando bot da Blaze...")
            
            controller.blaze_bot = BlazeDoubleBot(controller.config)
            controller.blaze_thread = threading.Thread(target=controller.blaze_bot.run)
            controller.blaze_thread.daemon = True
            controller.blaze_thread.start()
            controller.is_running = True
            
            query.edit_message_text("✅ Bot da Blaze iniciado com sucesso!")
            
        except Exception as e:
            query.edit_message_text(f"❌ Erro ao iniciar bot: {str(e)}")
    
    elif query.data == "stop_bot":
        if not controller.is_running:
            query.edit_message_text("⚠️ O bot da Blaze não está rodando!")
            return
        
        try:
            query.edit_message_text("🛑 Parando bot da Blaze...")
            
            if controller.blaze_bot:
                controller.blaze_bot.close_driver()
            controller.is_running = False
            
            query.edit_message_text("✅ Bot da Blaze parado com sucesso!")
            
        except Exception as e:
            query.edit_message_text(f"❌ Erro ao parar bot: {str(e)}")
    
    elif query.data == "balance":
        if not controller.is_running or not controller.blaze_bot:
            query.edit_message_text("⚠️ Bot não está rodando. Use /start_bot primeiro.")
            return
        
        try:
            balance = controller.blaze_bot.get_balance()
            balance_emoji = controller.get_balance_emoji(balance)
            
            balance_message = f"""
💰 **Saldo Atual**

{balance_emoji} **${balance:.2f}**

**Última atualização:** {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}
            """
            
            query.edit_message_text(balance_message, parse_mode='Markdown')
            
        except Exception as e:
            query.edit_message_text(f"❌ Erro ao obter saldo: {str(e)}")
    
    elif query.data == "help":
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
🔴 Vermelho (V): Após sequências específicas de preto
⚫ Preto (P): Após sequências específicas de vermelho
⚪ Branco (B): Cores neutras que não afetam as estratégias

**Notação das cores:**
- V = Vermelho (Red)
- P = Preto (Black)  
- B = Branco (White)

**Segurança:**
- Stop Loss: Para o bot se perder muito
- Stop Win: Para o bot se ganhar muito
- Martingale: Dobra a aposta após perdas (use com cuidado)

Para suporte, entre em contato com o desenvolvedor.
        """
        query.edit_message_text(help_message, parse_mode='Markdown')

def main():
    """Função principal para iniciar o bot do Telegram"""
    print("🤖 Iniciando Blaze Double Bot Controller...")
    print(f"📱 Token: {controller.token[:10]}...")
    
    # Cria o updater
    updater = Updater(token=controller.token, use_context=True)
    dispatcher = updater.dispatcher
    
    # Adiciona handlers
    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("status", status))
    dispatcher.add_handler(CommandHandler("config", config))
    dispatcher.add_handler(CommandHandler("start_bot", start_bot))
    dispatcher.add_handler(CommandHandler("stop_bot", stop_bot))
    dispatcher.add_handler(CommandHandler("balance", balance))
    dispatcher.add_handler(CommandHandler("help", help_command))
    dispatcher.add_handler(CallbackQueryHandler(button_callback))
    
    # Inicia o bot
    print("✅ Bot do Telegram iniciado!")
    print("📋 Comandos disponíveis: /start, /status, /config, /start_bot, /stop_bot, /balance, /help")
    print("🔗 Envie /start para o bot no Telegram para começar")
    
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
