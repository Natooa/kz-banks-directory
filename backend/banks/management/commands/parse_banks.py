import logging
from django.core.management.base import BaseCommand
from banks.services.egov_parser import run_bank_parsing

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Парсит данные банков второго уровня РК с портала egov.kz"

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Только показать что найдено, не сохранять в БД',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING(
            "🏦 Парсер банков второго уровня РК (egov.kz)"
        ))

        if options.get('dry_run'):
            self.stdout.write(self.style.WARNING("⚠️  Режим dry-run: данные не будут сохранены"))
            from banks.services.egov_parser import fetch_html, parse_banks
            html = fetch_html()
            banks = parse_banks(html)
            self.stdout.write(f"\nНайдено банков: {len(banks)}\n")
            for i, b in enumerate(banks, 1):
                self.stdout.write(
                    f"{i:>3}. {b['name']}\n"
                    f"     БИН: {b['bin']} | "
                    f"Лицензия: {b['license_number']} | "
                    f"Статус: {b['status']}\n"
                )
            return

        try:
            created, updated = run_bank_parsing()
            self.stdout.write(self.style.SUCCESS(
                f"\n✅ Успешно завершено!\n"
                f"   Создано новых банков: {created}\n"
                f"   Обновлено существующих: {updated}\n"
            ))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"❌ Ошибка: {e}"))
            raise