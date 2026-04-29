from django.db import models

class Bank(models.Model):
    STATUS_ACTIVE = 'active'
    STATUS_INACTIVE = 'inactive'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Действующий'),
        (STATUS_INACTIVE, 'Недействующий'),
    ]

    # Основные поля (из ТЗ)
    name = models.CharField('Название', max_length=255)
    bin = models.CharField('БИН', max_length=12, unique=True)
    license_number = models.CharField('Номер лицензии', max_length=100, blank=True)
    license_date = models.DateField('Дата выдачи лицензии', null=True, blank=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    address = models.TextField('Адрес', blank=True)
    website = models.URLField('Официальный сайт', max_length=300, blank=True)
    head = models.CharField('Председатель Правления', max_length=255, blank=True)
    founders = models.TextField('Крупные участники', blank=True)
    logo = models.ImageField('Логотип', upload_to='logos/', null=True, blank=True)

    # Расширенные поля (все что есть на egov.kz)
    board_chairman = models.CharField('Председатель Совета директоров', max_length=255, blank=True)
    board_members = models.TextField('Совет директоров', blank=True)
    management_board = models.TextField('Члены Правления', blank=True)
    chief_accountant = models.CharField('Главный бухгалтер', max_length=255, blank=True)
    phone = models.CharField('Телефон', max_length=200, blank=True)
    fax = models.CharField('Факс', max_length=200, blank=True)
    email = models.EmailField('E-mail', max_length=200, blank=True)
    custodian_license = models.CharField('Кастодиан (лицензия)', max_length=200, blank=True)
    broker_license = models.CharField('Брокеры-дилеры (лицензия)', max_length=200, blank=True)
    banking_holdings = models.TextField('Банковские холдинги', blank=True)
    banking_conglomerates = models.TextField('Банковские конгломераты', blank=True)

    class Meta:
        verbose_name = 'Банк'
        verbose_name_plural = 'Банки'
        ordering = ['name']

    def __str__(self):
        return self.name