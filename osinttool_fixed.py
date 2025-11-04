#!/data/data/com.termux/files/usr/bin/python3

import os
import sys
import requests
import phonenumbers
from time import sleep
from colorama import Fore, Style, init

init()

# === КОНФИГУРАЦИЯ API КЛЮЧЕЙ ===
API_KEYS = {
    'virustotal': 'YOUR_VIRUSTOTAL_API_KEY',
    'abuseipdb': 'YOUR_ABUSEIPDB_API_KEY',
    'shodan': 'YOUR_SHODAN_API_KEY',
    'whois': 'YOUR_WHOIS_API_KEY',  # для whois API сервисов
    'leakcheck': 'YOUR_LEAKCHECK_API_KEY',
    'numverify': 'YOUR_NUMVERIFY_API_KEY'  # для проверки номеров
}
# ===============================

def очистить_экран():
    os.system('clear')

def баннер():
    очистить_экран()
    print(Fore.GREEN + """
 ██░ ██  ▄▄▄       ██████  ██▓ ██▒   █▓
▓██░ ██▒▒████▄   ▒██    ▒ ▓██▒▓██░   █▒
▒██▀▀██░▒██  ▀█▄ ░ ▓██▄   ▒██▒ ▓██  █▒░
░▓█ ░██ ░██▄▄▄▄██  ▒   ██▒░██░  ▒██ █░░
░▓█▒░██▓ ▓█   ▓██▒██████▒▒░██░   ▒▀█░  
 ▒ ░░▒░▒ ▒▒   ▓▒█▒ ▒▓▒ ▒ ░░▓     ░ ▐░  
 ▒ ░▒░ ░  ▒   ▒▒ ░ ░▒  ░ ░ ▒ ░   ░ ░░  
 ░  ░░ ░  ░   ▒  ░  ░  ░   ▒ ░     ░░  
 ░  ░  ░      ░  ░     ░   ░        ░  
                                      ░ 
""" + Style.RESET_ALL)
    print(Fore.GREEN + " " * 15 + "HARZY OSINT TOOL" + Style.RESET_ALL)
    print(Fore.GREEN + " " * 12 + "Упрощённая версия" + Style.RESET_ALL)
    print("\n")

def главное_меню():
    баннер()
    print(Fore.GREEN + "[1]" + Style.RESET_ALL + " Поиск по IP")
    print(Fore.GREEN + "[2]" + Style.RESET_ALL + " Поиск по номеру телефона")
    print(Fore.GREEN + "[3]" + Style.RESET_ALL + " Расширенный поиск по IP")
    print(Fore.GREEN + "[4]" + Style.RESET_ALL + " Выход")
    
    выбор = input(Fore.GREEN + "\n[+] Выберите действие: " + Style.RESET_ALL)
    return выбор

def проверка_api_ключей():
    """Проверяет наличие API ключей"""
    отсутствующие = []
    for сервис, ключ in API_KEYS.items():
        if ключ.startswith('YOUR_') or not ключ:
            отсутствующие.append(сервис)
    
    if отсутствующие:
        print(Fore.YELLOW + f"[!] Отсутствуют API ключи для: {', '.join(отсутствующие)}" + Style.RESET_ALL)
        print(Fore.YELLOW + "[!] Некоторые функции будут ограничены" + Style.RESET_ALL)
        sleep(2)

def поиск_по_ip():
    баннер()
    print(Fore.GREEN + "[*] Поиск информации по IP" + Style.RESET_ALL)
    ip = input(Fore.GREEN + "\n[+] Введите IP-адрес: " + Style.RESET_ALL)
    
    try:
        print(Fore.GREEN + "\n[~] Ищем информацию..." + Style.RESET_ALL)
        ответ = requests.get(f"http://ip-api.com/json/{ip}?lang=ru", timeout=10)
        данные = ответ.json()
        
        if данные['status'] == 'success':
            print(Fore.GREEN + "\n[+] Найдена информация:" + Style.RESET_ALL)
            print(f"""
📍 Страна: {данные['country']}
🏙️ Регион: {данные['regionName']}
🏠 Город: {данные['city']}
📮 Индекс: {данные['zip']}
📡 Провайдер: {данные['isp']}
🏢 Организация: {данные['org']}
🌐 Координаты: {данные['lat']}, {данные['lon']}
⏰ Часовой пояс: {данные['timezone']}
            """)
            
            выбор = input(Fore.GREEN + "[?] Открыть карту? (д/н): " + Style.RESET_ALL).lower()
            if выбор == 'д':
                os.system(f"termux-open-url 'https://maps.google.com/?q={данные['lat']},{данные['lon']}'")
        else:
            print(Fore.RED + "[!] Ошибка: " + данные.get('message', 'Неизвестная ошибка') + Style.RESET_ALL)
    
    except Exception as e:
        print(Fore.RED + f"[!] Ошибка подключения: {str(e)}" + Style.RESET_ALL)
    
    input("\n[Нажмите Enter чтобы продолжить...]")

def расширенный_поиск_по_ip():
    баннер()
    print(Fore.GREEN + "[*] Расширенный поиск по IP" + Style.RESET_ALL)
    ip = input(Fore.GREEN + "\n[+] Введите IP-адрес: " + Style.RESET_ALL)
    
    try:
        print(Fore.GREEN + "\n[~] Собираем расширенную информацию..." + Style.RESET_ALL)
        
        # 1. Базовая геолокация
        ответ = requests.get(f"http://ip-api.com/json/{ip}?lang=ru", timeout=10)
        данные = ответ.json()
        
        if данные['status'] == 'success':
            print(Fore.GREEN + "\n[+] Базовая информация:" + Style.RESET_ALL)
            print(f"📍 Страна: {данные['country']}")
            print(f"🏙️ Город: {данные['city']}")
            print(f"📡 Провайдер: {данные['isp']}")
        
        # 2. AbuseIPDB проверка
        if API_KEYS['abuseipdb'] and not API_KEYS['abuseipdb'].startswith('YOUR_'):
            try:
                headers = {'Key': API_KEYS['abuseipdb'], 'Accept': 'application/json'}
                resp = requests.get(f"https://api.abuseipdb.com/api/v2/check?ipAddress={ip}", headers=headers, timeout=10)
                abuse_data = resp.json()
                print(Fore.GREEN + "\n[+] AbuseIPDB информация:" + Style.RESET_ALL)
                print(f"🔍 Уровень доверия: {abuse_data['data']['abuseConfidenceScore']}%")
                print(f"⚠️  Жалоб: {abuse_data['data']['totalReports']}")
            except:
                print(Fore.YELLOW + "[!] AbuseIPDB: API ключ неверный или сервис недоступен" + Style.RESET_ALL)
        else:
            print(Fore.YELLOW + "[!] AbuseIPDB: Добавьте API ключ для проверки репутации IP" + Style.RESET_ALL)
        
        # 3. VirusTotal проверка
        if API_KEYS['virustotal'] and not API_KEYS['virustotal'].startswith('YOUR_'):
            try:
                headers = {'x-apikey': API_KEYS['virustotal']}
                resp = requests.get(f"https://www.virustotal.com/api/v3/ip_addresses/{ip}", headers=headers, timeout=10)
                vt_data = resp.json()
                print(Fore.GREEN + "\n[+] VirusTotal информация:" + Style.RESET_ALL)
                print(f"🔍 Репутация: {vt_data['data']['attributes']['reputation']}")
            except:
                print(Fore.YELLOW + "[!] VirusTotal: API ключ неверный или сервис недоступен" + Style.RESET_ALL)
        else:
            print(Fore.YELLOW + "[!] VirusTotal: Добавьте API ключ для проверки угроз" + Style.RESET_ALL)
            
    except Exception as e:
        print(Fore.RED + f"[!] Ошибка: {str(e)}" + Style.RESET_ALL)
    
    input("\n[Нажмите Enter чтобы продолжить...]")

def поиск_по_номеру():
    баннер()
    print(Fore.GREEN + "[*] Поиск информации по номеру телефона" + Style.RESET_ALL)
    номер = input(Fore.GREEN + "\n[+] Введите номер (+7...): " + Style.RESET_ALL)
    
    try:
        print(Fore.GREEN + "\n[~] Анализируем номер..." + Style.RESET_ALL)
        parsed = phonenumbers.parse(номер, None)
        
        if phonenumbers.is_valid_number(parsed):
            print(Fore.GREEN + "\n[+] Информация о номере:" + Style.RESET_ALL)
            print(f"""
📞 Номер: {phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}
🌍 Страна: {phonenumbers.region_code_for_number(parsed)}
📱 Оператор: {phonenumbers.carrier.name_for_number(parsed, 'ru') or 'Неизвестно'}
✅ Номер действителен: Да
            """)
            
            # NumVerify API проверка
            if API_KEYS['numverify'] and not API_KEYS['numverify'].startswith('YOUR_'):
                try:
                    resp = requests.get(f"http://apilayer.net/api/validate?access_key={API_KEYS['numverify']}&number={номер}")
                    num_data = resp.json()
                    if num_data['valid']:
                        print(Fore.GREEN + "[+] NumVerify информация:" + Style.RESET_ALL)
                        print(f"📍 Локация: {num_data['location']}")
                        print(f"📞 Тип линии: {num_data['line_type']}")
                except:
                    print(Fore.YELLOW + "[!] NumVerify: API ключ неверный" + Style.RESET_ALL)
            
            print(Fore.GREEN + "\n[+] Ссылки для поиска:" + Style.RESET_ALL)
            print(f"💬 Telegram: https://t.me/{номер}")
            print(f"📱 WhatsApp: https://wa.me/{номер}")
            print(f"🔍 Google: https://www.google.com/search?q={номер}")
            
        else:
            print(Fore.RED + "[!] Неверный номер телефона" + Style.RESET_ALL)
    
    except Exception as e:
        print(Fore.RED + f"[!] Ошибка: {str(e)}" + Style.RESET_ALL)
    
    input("\n[Нажмите Enter чтобы продолжить...]")

def main():
    # Проверяем зависимости
    try:
        import phonenumbers
    except ImportError:
        print(Fore.GREEN + "[~] Устанавливаем необходимые библиотеки..." + Style.RESET_ALL)
        os.system("pip install requests phonenumbers colorama > /dev/null 2>&1")
        print(Fore.GREEN + "[+] Установка завершена!" + Style.RESET_ALL)
        sleep(1)
    
    # Проверяем API ключи
    проверка_api_ключей()
    
    while True:
        try:
            выбор = главное_меню()
            
            if выбор == '1':
                поиск_по_ip()
            elif выбор == '2':
                поиск_по_номеру()
            elif выбор == '3':
                расширенный_поиск_по_ip()
            elif выбор == '4':
                баннер()
                print(Fore.GREEN + "\n[+] Спасибо за использование! До свидания!" + Style.RESET_ALL)
                sleep(2)
                sys.exit()
            else:
                print(Fore.RED + "[!] Неверный выбор" + Style.RESET_ALL)
                sleep(1)
        
        except KeyboardInterrupt:
            print(Fore.RED + "\n[!] Выход из программы..." + Style.RESET_ALL)
            sys.exit()
        except Exception as e:
            print(Fore.RED + f"\n[!] Произошла ошибка: {str(e)}" + Style.RESET_ALL)
            input("[Нажмите Enter чтобы продолжить...]")

if __name__ == "__main__":
    main()
