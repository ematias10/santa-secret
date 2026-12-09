"""Registra cuándo se envió el link personal por WhatsApp a cada miembro."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("groups", "0002_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="groupmembership",
            name="whatsapp_sent_at",
            field=models.DateTimeField(blank=True, null=True, verbose_name="Link enviado por WhatsApp"),
        ),
    ]
