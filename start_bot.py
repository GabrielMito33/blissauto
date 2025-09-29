#!/usr/bin/env python3
"""
Script principal para iniciar o sistema completo
Inclui: Bot do Telegram + Bot da Blaze
"""

import asyncio
import threading
import time
import sys
import os
from telegram_bot_simple import main as telegram_main
from bot import BlazeDoubleBot
import json

def check_dependencies():
    """Verifica se todas as dependências estão instaladas"""
    try:
        import telegram
        import selenium
        import undetected_chromedriver
        import requests
        print("✅ Todas as dependências estão instaladas")
        return True
    except ImportError as e:
        print(f"❌ Dependência faltando: {e}")
        print("📦 Execute: pip install -r requirements.txt")
        return False

def check_config():
    """Verifica se o arquivo de configuração existe"""
    if not os.path.exists('config.json'):
        print("❌ Arquivo config.json não encontrado")
        print("📝 Criando config.json padrão...")
        
        default_config = {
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
        
        with open('config.json', 'w') as f:
            json.dump(default_config, f, indent=4)
        
        print("✅ config.json criado com configurações padrão")
        return True
    
    print("✅ Arquivo config.json encontrado")
    return True

def main():
    """Função principal"""
    print("🚀 Blaze Double Bot - Sistema Completo")
    print("=" * 50)
    
    # Verificações iniciais
    if not check_dependencies():
        sys.exit(1)
    
    if not check_config():
        sys.exit(1)
    
    print("\n📋 Opções disponíveis:")
    print("1. Iniciar apenas o Bot do Telegram")
    print("2. Iniciar Bot do Telegram + Bot da Blaze")
    print("3. Iniciar apenas o Bot da Blaze (modo direto)")
    print("4. Sair")
    
    while True:
        try:
            choice = input("\nEscolha uma opção (1-4): ").strip()
            
            if choice == "1":
                print("\n🤖 Iniciando Bot do Telegram...")
                print("📱 Acesse seu bot no Telegram e envie /start")
                telegram_main()
                break
                
            elif choice == "2":
                print("\n🤖 Iniciando sistema completo...")
                print("📱 Bot do Telegram será iniciado em segundo plano")
                print("🎯 Bot da Blaze será controlado via Telegram")
                
                # Inicia o bot do Telegram em thread separada
                telegram_thread = threading.Thread(target=telegram_main)
                telegram_thread.daemon = True
                telegram_thread.start()
                
                print("✅ Sistema iniciado! Use o Telegram para controlar o bot da Blaze")
                print("⏹️ Pressione Ctrl+C para parar")
                
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    print("\n🛑 Parando sistema...")
                    break
                    
            elif choice == "3":
                print("\n🎯 Iniciando Bot da Blaze (modo direto)...")
                try:
                    with open('config.json', 'r') as f:
                        config = json.load(f)
                    
                    bot = BlazeDoubleBot(config)
                    bot.run()
                except Exception as e:
                    print(f"❌ Erro ao iniciar bot: {e}")
                break
                
            elif choice == "4":
                print("👋 Saindo...")
                break
                
            else:
                print("❌ Opção inválida. Escolha 1, 2, 3 ou 4.")
                
        except KeyboardInterrupt:
            print("\n👋 Saindo...")
            break
        except Exception as e:
            print(f"❌ Erro: {e}")

if __name__ == "__main__":
    main()
