"""Создаёт WebP-копии уже загруженных картинок: карточек новостей и баннеров акций.

Новые загрузки получают копии автоматически (make_webp_copy в save()), эта
команда — для файлов, загруженных до этого. Шаблоны показывают копию, если она
есть рядом с оригиналом, иначе оригинал, поэтому команду можно запускать
безопасно и повторно. Копии уезжают на прод вместе с media/.

Запуск локально: python manage.py optimize_webp_copies
"""

from __future__ import annotations

from django.core.management.base import BaseCommand, CommandError

from content.models import Announcement, News, make_webp_copy


class Command(BaseCommand):
    help = 'Создаёт WebP-копии картинок новостей (для карточек) и баннеров акций'

    def handle(self, *args, **options) -> None:
        try:
            from PIL import features
            if not features.check('webp'):
                raise CommandError('Pillow собран без поддержки WebP')
        except ImportError as exc:
            raise CommandError('Pillow не установлен') from exc

        made = skipped = 0
        for news in News.objects.exclude(main_image='').only('main_image'):
            if make_webp_copy(news.main_image, 'card'):
                made += 1
            else:
                skipped += 1
        for announcement in Announcement.objects.exclude(image='').only('image'):
            if make_webp_copy(announcement.image, 'full'):
                made += 1
            else:
                skipped += 1
        self.stdout.write(self.style.SUCCESS(f'WebP-копий создано: {made}; пропущено: {skipped}'))
