#!/bin/bash
# Build the .flatpak bundle. Needs flatpak + flatpak-builder installed
# (Ubuntu: sudo apt install flatpak flatpak-builder), run from project root.
set -e
cd "$(dirname "$0")/../.."
flatpak remote-add --if-not-exists --user flathub https://flathub.org/repo/flathub.flatpakrepo
flatpak-builder --user --install-deps-from=flathub --force-clean --repo=repo build-dir packaging/flatpak/org.jordan.MinesweeperPrototype.yml
flatpak build-bundle repo minesweeper-prototype.flatpak org.jordan.MinesweeperPrototype
echo "Built minesweeper-prototype.flatpak — install with: flatpak install --user minesweeper-prototype.flatpak"
