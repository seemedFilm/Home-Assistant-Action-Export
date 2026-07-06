#!/usr/bin/env python3
"""
Home Assistant Actions Export Tool
Exportiert alle verfügbaren Services/Actions aus Home Assistant
"""

import json
import sys
import aiohttp
import asyncio
import ssl
from typing import Dict, Any, List


async def get_services(ha_url: str, token: str, verify_ssl: bool = True) -> Dict[str, Any]:
    """
    Holt alle verfügbaren Services von Home Assistant

    Args:
        ha_url: Home Assistant URL (z.B. http://homeassistant.local:8123)
        token: Long-lived access token
        verify_ssl: SSL-Zertifikat überprüfen

    Returns:
        Dictionary mit allen Services
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # SSL-Context konfigurieren
    ssl_context = None
    if ha_url.startswith('https://'):
        if not verify_ssl:
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE

    connector = aiohttp.TCPConnector(ssl=ssl_context)

    async with aiohttp.ClientSession(connector=connector) as session:
        async with session.get(f"{ha_url}/api/services", headers=headers) as response:
            if response.status == 200:
                return await response.json()
            else:
                raise Exception(f"Fehler beim Abrufen der Services: {response.status} - {await response.text()}")


def format_service_details(services: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Formatiert die Service-Daten für bessere Lesbarkeit

    Args:
        services: Rohe Service-Daten von Home Assistant

    Returns:
        Formatierte Service-Liste
    """
    formatted = []

    for domain in services:
        domain_name = domain.get("domain", "unknown")

        for service_name, service_data in domain.get("services", {}).items():
            service_info = {
                "domain": domain_name,
                "service": service_name,
                "full_name": f"{domain_name}.{service_name}",
                "name": service_data.get("name", service_name),
                "description": service_data.get("description", ""),
                "fields": {}
            }

            # Fields/Parameter extrahieren
            fields = service_data.get("fields", {})
            for field_name, field_data in fields.items():
                service_info["fields"][field_name] = {
                    "name": field_data.get("name", field_name),
                    "description": field_data.get("description", ""),
                    "required": field_data.get("required", False),
                    "example": field_data.get("example"),
                    "selector": field_data.get("selector"),
                    "default": field_data.get("default")
                }

            # Target-Informationen
            if "target" in service_data:
                service_info["target"] = service_data["target"]

            formatted.append(service_info)

    return formatted


def export_to_json(services: List[Dict[str, Any]], filename: str = "ha_actions.json"):
    """Exportiert Services als JSON"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(services, f, indent=2, ensure_ascii=False)
    print(f"✓ Services exportiert nach: {filename}")


def export_to_markdown(services: List[Dict[str, Any]], filename: str = "ha_actions.md"):
    """Exportiert Services als Markdown-Dokumentation"""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("# Home Assistant Actions/Services\n\n")
        f.write(f"Gesamt: **{len(services)} Services**\n\n")

        # Nach Domain gruppieren
        domains = {}
        for service in services:
            domain = service["domain"]
            if domain not in domains:
                domains[domain] = []
            domains[domain].append(service)

        # Inhaltsverzeichnis
        f.write("## Inhaltsverzeichnis\n\n")
        for domain in sorted(domains.keys()):
            f.write(f"- [{domain}](#{domain}) ({len(domains[domain])} Services)\n")
        f.write("\n---\n\n")

        # Services dokumentieren
        for domain in sorted(domains.keys()):
            f.write(f"## {domain}\n\n")

            for service in sorted(domains[domain], key=lambda x: x["service"]):
                f.write(f"### {service['full_name']}\n\n")

                if service.get("name"):
                    f.write(f"**Name:** {service['name']}\n\n")

                if service.get("description"):
                    f.write(f"{service['description']}\n\n")

                # Fields/Parameter
                if service.get("fields"):
                    f.write("**Parameter:**\n\n")
                    for field_name, field_data in service["fields"].items():
                        required = "**[Erforderlich]**" if field_data.get("required") else "[Optional]"
                        f.write(f"- `{field_name}` {required}\n")
                        if field_data.get("description"):
                            f.write(f"  - {field_data['description']}\n")
                        if field_data.get("example"):
                            f.write(f"  - Beispiel: `{field_data['example']}`\n")
                        if field_data.get("default"):
                            f.write(f"  - Standard: `{field_data['default']}`\n")
                    f.write("\n")

                # Target-Info
                if service.get("target"):
                    f.write("**Target:** Dieser Service unterstützt Entity/Device/Area Targeting\n\n")

                f.write("---\n\n")

    print(f"✓ Dokumentation exportiert nach: {filename}")


def export_to_csv(services: List[Dict[str, Any]], filename: str = "ha_actions.csv"):
    """Exportiert Services als CSV (vereinfacht)"""
    import csv

    with open(filename, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Domain', 'Service', 'Full Name', 'Name', 'Description', 'Fields Count', 'Has Target'])

        for service in services:
            writer.writerow([
                service['domain'],
                service['service'],
                service['full_name'],
                service.get('name', ''),
                service.get('description', ''),
                len(service.get('fields', {})),
                'Ja' if service.get('target') else 'Nein'
            ])

    print(f"✓ CSV exportiert nach: {filename}")


async def main():
    """Hauptfunktion"""
    print("Home Assistant Actions Exporter")
    print("=" * 50)

    # Konfiguration
    verify_ssl = True
    if len(sys.argv) >= 3:
        ha_url = sys.argv[1]
        token = sys.argv[2]
        # Optional: --no-ssl-verify Parameter
        if len(sys.argv) >= 4 and sys.argv[3] == '--no-ssl-verify':
            verify_ssl = False
    else:
        print("\nBitte gib deine Home Assistant URL ein:")
        print("(z.B. http://homeassistant.local:8123 oder https://ha.example.com)")
        ha_url = input("URL: ").strip()

        print("\nBitte gib deinen Long-lived Access Token ein:")
        print("(Erstellen unter: Profil > Sicherheit > Long-lived access tokens)")
        token = input("Token: ").strip()

        # Bei HTTPS nach SSL-Verifikation fragen
        if ha_url.startswith('https://'):
            print("\nSSL-Zertifikat überprüfen? (j/n)")
            print("(Bei selbst-signierten Zertifikaten 'n' wählen)")
            verify_input = input("SSL verifizieren [j]: ").strip().lower()
            verify_ssl = verify_input != 'n'

    if not ha_url or not token:
        print("❌ Fehler: URL und Token sind erforderlich!")
        print("\nVerwendung: python export_actions.py <HA_URL> <TOKEN> [--no-ssl-verify]")
        sys.exit(1)

    # URL bereinigen und Protokoll prüfen
    ha_url = ha_url.rstrip('/')

    # Wenn https:// angegeben wurde aber SSL-Fehler wahrscheinlich: Hinweis geben
    if ha_url.startswith('https://') and not verify_ssl:
        print("⚠️  SSL-Verifikation deaktiviert (selbst-signiertes Zertifikat)")

    try:
        print(f"\n📡 Verbinde zu {ha_url}...")

        # Ersten Versuch mit den angegebenen Einstellungen
        try:
            services_raw = await get_services(ha_url, token, verify_ssl)
        except (aiohttp.ClientSSLError, ssl.SSLError) as e:
            if 'https://' in ha_url:
                print(f"\n⚠️  SSL-Fehler: {e}")
                print("Versuche ohne SSL-Verifikation...")
                services_raw = await get_services(ha_url, token, verify_ssl=False)
            else:
                raise
        except aiohttp.ClientConnectorError as e:
            # Wenn HTTPS fehlschlägt, HTTP vorschlagen
            if ha_url.startswith('https://'):
                http_url = ha_url.replace('https://', 'http://')
                print(f"\n⚠️  Verbindungsfehler mit HTTPS")
                print(f"Versuche HTTP stattdessen: {http_url}")
                services_raw = await get_services(http_url, token, verify_ssl=False)
                ha_url = http_url
            else:
                raise

        print(f"✓ {len(services_raw)} Domains gefunden")

        print("\n🔄 Formatiere Services...")
        services = format_service_details(services_raw)

        print(f"✓ {len(services)} Services verarbeitet\n")

        # Exportieren
        print("📝 Exportiere Daten...\n")
        export_to_json(services)
        export_to_markdown(services)
        export_to_csv(services)

        # Statistiken
        print(f"\n📊 Statistiken:")
        print(f"   - Gesamt Services: {len(services)}")
        print(f"   - Domains: {len(set(s['domain'] for s in services))}")
        print(f"   - Services mit Parametern: {sum(1 for s in services if s.get('fields'))}")
        print(f"   - Services mit Target: {sum(1 for s in services if s.get('target'))}")

        # Top 5 Domains
        from collections import Counter
        domain_counts = Counter(s['domain'] for s in services)
        print(f"\n   Top 5 Domains:")
        for domain, count in domain_counts.most_common(5):
            print(f"   - {domain}: {count} Services")

        print("\n✓ Export abgeschlossen!")

    except Exception as e:
        print(f"\n❌ Fehler: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
