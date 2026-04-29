import re
import logging
import requests
import urllib3
from bs4 import BeautifulSoup
from datetime import datetime
from banks.models import Bank

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logger = logging.getLogger(__name__)

EGOV_URL = "https://egov.kz/cms/ru/articles/banks"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ru-RU,ru;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# HTML ключ (нормализованный) → ключ в нашем словаре data
FIELD_MAP = {
    "бин": "bin",
    "председатель совета директоров": "board_chairman",
    "председатель правления": "head",
    "совет директоров": "board_members",
    "члены правления": "management_board",
    "главный бухгалтер": "chief_accountant",
    "адрес (город, улица, дом, квартира)": "address",
    "адрес": "address",
    "телефон": "phone",
    "факс": "fax",
    "e-mail": "email",
    "web-сайт": "website",
    "банки второго уровня": "license_raw",
    "лицензия": "license_raw",
    "кастодиан": "custodian_license",
    "брокеры-дилеры": "broker_license",
    "крупные участники": "founders",
    "банковские холдинги": "banking_holdings",
    "банковские конгломераты": "banking_conglomerates",
    "страховые холдинги": "banking_holdings",
}

INACTIVE_KEYWORDS = ["отозван", "аннулирован", "недействующ", "ликвидир", "прекращ"]


def fetch_html() -> str:
    session = requests.Session()
    session.headers.update(HEADERS)
    resp = session.get(EGOV_URL, timeout=30, verify=False)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    return resp.text


def normalize_key(raw: str) -> str:
    """Нормализовать ключ: нижний регистр, убрать лишние пробелы и двоеточие"""
    # Убираем невидимые символы Unicode
    text = raw.replace('\u200b', '').replace('\xa0', ' ').replace('\u200f', '')
    text = re.sub(r'\s+', ' ', text).strip().lower().rstrip(':').strip()
    return text


def extract_all_trs(table):
    """
    Рекурсивно собрать все <tr> из таблицы,
    включая вложенные таблицы (Ситибанк, ICBC, Freedom Bank).
    """
    rows = []
    for element in table.children:
        if element.name == 'tbody':
            for tr in element.children:
                if tr.name == 'tr':
                    rows.append(tr)
        elif element.name == 'tr':
            rows.append(element)
    return rows


def extract_table_data(table) -> dict:
    """
    Парсим таблицу egov.kz.

    Два типа структуры:
    1. Обычная: <tr><td><strong>Ключ</strong></td><td>Значение</td></tr>
    2. Вложенная (Ситибанк, ICBC): внешняя таблица содержит <tr><td><table>...</table></td></tr>
    """
    data = {}

    # Проверяем: есть ли вложенная таблица как единственный контент первой ячейки
    # Это паттерн для Ситибанк, ICBC, Фридом
    first_tr = table.find("tr")
    if first_tr:
        tds = first_tr.find_all("td", recursive=False)
        if len(tds) == 1:
            nested = tds[0].find("table")
            if nested:
                return extract_table_data(nested)

    # Обычная таблица — парсим строки
    for tr in table.find_all("tr"):
        tds = tr.find_all("td", recursive=False)

        # Пропускаем строки с одной ячейкой (разделители)
        if len(tds) < 2:
            continue

        # Ключ из <strong>
        strong = tds[0].find("strong")
        if strong:
            raw_key = strong.get_text(separator=" ", strip=True)
        else:
            raw_key = tds[0].get_text(separator=" ", strip=True)

        key = normalize_key(raw_key)
        if not key:
            continue

        field = FIELD_MAP.get(key)
        if not field:
            continue  # Пропускаем незнакомые поля

        # Значение
        if field == "website":
            # Для сайта берём href из <a>
            a_tag = tds[1].find("a")
            if a_tag and a_tag.get("href"):
                val = a_tag["href"].strip()
            else:
                val = tds[1].get_text(separator=" ", strip=True)
        else:
            val = tds[1].get_text(separator=" ", strip=True)

        val = val.strip()
        if not val:
            continue

        # Для полей которые могут повторяться — объединяем
        if field in ("founders", "banking_holdings") and field in data:
            data[field] = data[field] + "; " + val
        else:
            if field not in data:  # Берём первое вхождение
                data[field] = val

    return data


def parse_license(raw: str):
    """Из 'Лицензия: № 1.2.29/197/36 от 03.02.2020' → (номер, дата)"""
    if not raw:
        return "", None

    license_number = ""
    license_date = None

    # Номер лицензии — после № до пробела
    num_match = re.search(r'[№#]\s*([\w.\/\-]+)', raw)
    if num_match:
        license_number = num_match.group(1).strip()

    # Если нет №, попробуем найти просто число типа "1.1.121"
    if not license_number:
        num_match2 = re.search(r'(\d+\.\d+[\d./]*)', raw)
        if num_match2:
            license_number = num_match2.group(1)

    # Дата
    date_match = re.search(r'(\d{2}[.]\d{2}[.]\d{4})', raw)
    if date_match:
        try:
            license_date = datetime.strptime(date_match.group(1), "%d.%m.%Y").date()
        except ValueError:
            pass

    return license_number, license_date


def clean_website(url: str) -> str:
    if not url:
        return ""
    # Убираем пробелы внутри url (баг egov: "www. shinhan.kz")
    url = re.sub(r'\s+', '', url)
    # Убираем дублирование схемы
    url = re.sub(r'https?://https?:/+', 'https://', url)
    if url and not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url[:300]


def clean_email(raw: str) -> str:
    if not raw:
        return ""
    match = re.search(r'[\w.\-+]+@[\w.\-]+\.[a-zA-Z]{2,}', raw)
    return match.group(0)[:200] if match else ""


def parse_status(name: str) -> str:
    for kw in INACTIVE_KEYWORDS:
        if kw in name.lower():
            return Bank.STATUS_INACTIVE
    return Bank.STATUS_ACTIVE


def parse_banks(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    results = []
    seen_bins = set()

    slidedowns = soup.find_all("div", class_="slidedown")
    logger.info(f"Найдено slidedown блоков: {len(slidedowns)}")

    for slidedown in slidedowns:
        # Название банка
        h3 = slidedown.find("h3", class_="slidedown-title")
        if not h3:
            continue
        name = h3.get_text(separator=" ", strip=True)
        if not name:
            continue

        # Контент с таблицей
        content_div = slidedown.find("div", class_="slidedown-content")
        if not content_div:
            logger.warning(f"Нет slidedown-content для '{name}'")
            continue

        table = content_div.find("table")
        if not table:
            logger.warning(f"Нет таблицы для '{name}'")
            continue

        # Отладка: выводим все найденные ключи
        data = extract_table_data(table)
        logger.debug(f"'{name}' — найденные поля: {list(data.keys())}")

        # БИН
        bin_raw = data.get("bin", "").strip()
        bin_clean = re.sub(r'\D', '', bin_raw)

        if len(bin_clean) < 9:
            logger.warning(
                f"Пропускаем '{name}': нет БИН. "
                f"Все поля: {list(data.keys())}"
            )
            continue

        if bin_clean in seen_bins:
            logger.warning(f"Дубликат БИН {bin_clean}, пропускаем '{name}'")
            continue
        seen_bins.add(bin_clean)

        # Лицензия
        license_raw = data.get("license_raw", "")
        license_number, license_date = parse_license(license_raw)

        # Кастодиан и брокер
        custodian_num, _ = parse_license(data.get("custodian_license", ""))
        broker_num, _ = parse_license(data.get("broker_license", ""))

        bank_data = {
            "name": name,
            "bin": bin_clean,
            "license_number": license_number,
            "license_date": license_date,
            "status": parse_status(name),
            "address": data.get("address", "").strip(),
            "website": clean_website(data.get("website", "")),
            "head": data.get("head", "").strip(),
            "founders": data.get("founders", "").strip(),
            "board_chairman": data.get("board_chairman", "").strip(),
            "board_members": data.get("board_members", "").strip(),
            "management_board": data.get("management_board", "").strip(),
            "chief_accountant": data.get("chief_accountant", "").strip(),
            "phone": data.get("phone", "").strip(),
            "fax": data.get("fax", "").strip(),
            "email": clean_email(data.get("email", "")),
            "custodian_license": custodian_num,
            "broker_license": broker_num,
            "banking_holdings": data.get("banking_holdings", "").strip(),
            "banking_conglomerates": data.get("banking_conglomerates", "").strip(),
        }

        results.append(bank_data)
        logger.info(f"✅ {name} | БИН: {bin_clean} | Лицензия: {license_number}")

    logger.info(f"Итого найдено: {len(results)} банков")
    return results


def save_banks(banks_data: list[dict]) -> tuple[int, int]:
    created = updated = 0
    for item in banks_data:
        bin_val = item.pop("bin")
        try:
            _, is_created = Bank.objects.update_or_create(
                bin=bin_val,
                defaults=item,
            )
            if is_created:
                created += 1
            else:
                updated += 1
        except Exception as e:
            logger.error(f"Ошибка сохранения БИН {bin_val}: {e}")
    return created, updated


def run_bank_parsing() -> tuple[int, int]:
    logger.info(f"Загружаем {EGOV_URL}")
    html = fetch_html()
    banks = parse_banks(html)
    if not banks:
        logger.warning("Банки не найдены!")
        return 0, 0
    return save_banks(banks)