#!/bin/bash
set -e

# Detect package manager
detect_pkg_manager() {
    if command -v apt-get &> /dev/null; then
        echo "apt"
    elif command -v dnf &> /dev/null; then
        echo "dnf"
    elif command -v yum &> /dev/null; then
        echo "yum"
    elif command -v pacman &> /dev/null; then
        echo "pacman"
    elif command -v zypper &> /dev/null; then
        echo "zypper"
    else
        echo "unknown"
    fi
}

# Install Docker on apt-based (Debian/Ubuntu)
install_docker_apt() {
    echo "Detected apt-based system. Removing old packages..."
    for pkg in docker.io docker-doc docker-compose docker-compose-v2 podman-docker containerd runc; do
        sudo apt-get remove -y "$pkg" || true
    done

    sudo apt-get update
    sudo apt-get install -y ca-certificates curl
    sudo install -m 0755 -d /etc/apt/keyrings
    sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    sudo chmod a+r /etc/apt/keyrings/docker.asc

    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
    $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

    sudo apt-get update
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
}

# Install Docker on dnf-based (Fedora, RHEL 8+)
install_docker_dnf() {
    echo "Detected dnf-based system."
    sudo dnf remove -y docker docker-client docker-client-latest docker-common docker-latest docker-latest-logrotate docker-logrotate docker-selinux docker-engine-selinux docker-engine || true
    sudo dnf -y install dnf-plugins-core
    sudo dnf config-manager --add-repo https://download.docker.com/linux/fedora/docker-ce.repo
    sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    sudo systemctl enable --now docker
}

# Install Docker on yum-based (CentOS 7, RHEL 7)
install_docker_yum() {
    echo "Detected yum-based system."
    sudo yum remove -y docker docker-client docker-client-latest docker-common docker-latest docker-latest-logrotate docker-logrotate docker-selinux docker-engine-selinux docker-engine || true
    sudo yum install -y yum-utils
    sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
    sudo yum install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    sudo systemctl enable --now docker
}

# Install Docker on Arch Linux (pacman)
install_docker_pacman() {
    echo "Detected Arch Linux."
    sudo pacman -Syu --noconfirm
    sudo pacman -S --noconfirm docker docker-compose
    sudo systemctl enable --now docker
}

# Install Docker on openSUSE (zypper)
install_docker_zypper() {
    echo "Detected openSUSE."
    sudo zypper remove -y docker docker-compose || true
    sudo zypper addrepo https://download.docker.com/linux/opensuse/docker-ce.repo
    sudo zypper refresh
    sudo zypper install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    sudo systemctl enable --now docker
}

# Main
PKG_MGR=$(detect_pkg_manager)
case "$PKG_MGR" in
    apt)
        install_docker_apt
        ;;
    dnf)
        install_docker_dnf
        ;;
    yum)
        install_docker_yum
        ;;
    pacman)
        install_docker_pacman
        ;;
    zypper)
        install_docker_zypper
        ;;
    *)
        echo "Unsupported package manager. Please install Docker manually."
        exit 1
        ;;
esac

# Post-install: add user to docker group
sudo usermod -aG docker "$USER"
echo "--- Installation completed successfully! Please log out and log back in to apply group changes. ---"
docker compose version