#!/usr/bin/env python3
"""
Script para trocar estratégias facilmente
"""

import json
import os

def load_strategies():
    """Carrega as estratégias de exemplo"""
    try:
        with open('strategies_examples.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ Arquivo strategies_examples.json não encontrado")
        return None

def load_config():
    """Carrega configuração atual"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ Arquivo config.json não encontrado")
        return None

def save_config(config):
    """Salva configuração"""
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=4)

def show_strategies():
    """Mostra estratégias disponíveis"""
    strategies = load_strategies()
    if not strategies:
        return
    
    print("\n📋 **Estratégias Disponíveis:**")
    print("=" * 50)
    
    for name, strategy in strategies['strategies_examples'].items():
        print(f"\n🎯 **{name.upper()}**")
        print(f"📝 {strategy['description']}")
        print(f"🔴 Sequências Vermelho: {len(strategy['red'])}")
        print(f"⚫ Sequências Preto: {len(strategy['black'])}")
        
        print("   Exemplos de sequências:")
        for i, seq in enumerate(strategy['red'][:2]):
            print(f"   🔴 {i+1}: {' → '.join(seq)}")
        for i, seq in enumerate(strategy['black'][:2]):
            print(f"   ⚫ {i+1}: {' → '.join(seq)}")

def change_strategy():
    """Permite trocar estratégia"""
    strategies = load_strategies()
    config = load_config()
    
    if not strategies or not config:
        return
    
    print("\n🔄 **Trocar Estratégia**")
    print("=" * 30)
    
    # Mostra estratégias
    strategy_names = list(strategies['strategies_examples'].keys())
    
    for i, name in enumerate(strategy_names, 1):
        strategy = strategies['strategies_examples'][name]
        print(f"{i}. {name.upper()} - {strategy['description']}")
    
    print(f"{len(strategy_names) + 1}. Personalizada")
    print("0. Cancelar")
    
    while True:
        try:
            choice = int(input(f"\nEscolha uma estratégia (0-{len(strategy_names) + 1}): "))
            
            if choice == 0:
                print("❌ Operação cancelada")
                return
            
            elif choice == len(strategy_names) + 1:
                # Estratégia personalizada
                print("\n✏️ **Estratégia Personalizada**")
                print("Digite as sequências no formato: V,P,P,V (separadas por vírgula)")
                print("V=Vermelho, P=Preto, B=Branco")
                
                red_sequences = []
                black_sequences = []
                
                print("\n🔴 **Sequências para apostar em VERMELHO:**")
                print("(Digite 'fim' para terminar)")
                while True:
                    seq = input("Sequência: ").strip().upper()
                    if seq.lower() == 'fim':
                        break
                    if seq:
                        red_sequences.append(seq.split(','))
                
                print("\n⚫ **Sequências para apostar em PRETO:**")
                print("(Digite 'fim' para terminar)")
                while True:
                    seq = input("Sequência: ").strip().upper()
                    if seq.lower() == 'fim':
                        break
                    if seq:
                        black_sequences.append(seq.split(','))
                
                if red_sequences or black_sequences:
                    config['strategies'] = {
                        "red": red_sequences,
                        "black": black_sequences
                    }
                    save_config(config)
                    print("✅ Estratégia personalizada salva!")
                else:
                    print("❌ Nenhuma sequência foi adicionada")
                return
            
            elif 1 <= choice <= len(strategy_names):
                # Estratégia pré-definida
                strategy_name = strategy_names[choice - 1]
                strategy = strategies['strategies_examples'][strategy_name]
                
                config['strategies'] = {
                    "red": strategy['red'],
                    "black": strategy['black']
                }
                
                save_config(config)
                print(f"✅ Estratégia '{strategy_name.upper()}' aplicada com sucesso!")
                return
            
            else:
                print("❌ Opção inválida")
                
        except ValueError:
            print("❌ Digite um número válido")
        except KeyboardInterrupt:
            print("\n❌ Operação cancelada")
            return

def show_current_strategy():
    """Mostra estratégia atual"""
    config = load_config()
    if not config:
        return
    
    print("\n📊 **Estratégia Atual:**")
    print("=" * 30)
    
    strategies = config.get('strategies', {})
    red_count = len(strategies.get('red', []))
    black_count = len(strategies.get('black', []))
    
    print(f"🔴 Sequências Vermelho: {red_count}")
    print(f"⚫ Sequências Preto: {black_count}")
    
    if red_count > 0:
        print("\n🔴 **Sequências para apostar em VERMELHO:**")
        for i, seq in enumerate(strategies['red'][:5], 1):
            print(f"   {i}. {' → '.join(seq)}")
        if red_count > 5:
            print(f"   ... e mais {red_count - 5} sequências")
    
    if black_count > 0:
        print("\n⚫ **Sequências para apostar em PRETO:**")
        for i, seq in enumerate(strategies['black'][:5], 1):
            print(f"   {i}. {' → '.join(seq)}")
        if black_count > 5:
            print(f"   ... e mais {black_count - 5} sequências")

def main():
    """Função principal"""
    print("🎯 **Gerenciador de Estratégias - Blaze Double Bot**")
    print("=" * 60)
    
    while True:
        print("\n📋 **Menu Principal:**")
        print("1. Ver estratégias disponíveis")
        print("2. Ver estratégia atual")
        print("3. Trocar estratégia")
        print("4. Sair")
        
        try:
            choice = input("\nEscolha uma opção (1-4): ").strip()
            
            if choice == "1":
                show_strategies()
            elif choice == "2":
                show_current_strategy()
            elif choice == "3":
                change_strategy()
            elif choice == "4":
                print("👋 Saindo...")
                break
            else:
                print("❌ Opção inválida")
                
        except KeyboardInterrupt:
            print("\n👋 Saindo...")
            break
        except Exception as e:
            print(f"❌ Erro: {e}")

if __name__ == "__main__":
    main()
