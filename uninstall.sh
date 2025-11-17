#!/bin/bash

echo "🗑️  Desinstalando Code Partner..."


sudo rm -f /usr/local/bin/cp-partner
sudo rm -f /usr/local/bin/cp-interactive


read -p "❌ Remover configurações em ~/.config/code-partner? (s/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Ss]$ ]]; then
    rm -rf ~/.config/code-partner
    echo "✅ Configurações removidas"
fi

echo "✅ Code Partner desinstalado"