"""Agrega teléfono, miembros gestionados, link personal y PIN de respaldo."""
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="user",
            name="email",
            field=models.EmailField(blank=True, max_length=254, null=True, unique=True, verbose_name="Correo electrónico"),
        ),
        migrations.AddField(
            model_name="user",
            name="phone",
            field=models.CharField(blank=True, max_length=16, null=True, unique=True, verbose_name="Teléfono (+569XXXXXXXX)"),
        ),
        migrations.AddField(
            model_name="user",
            name="is_managed_member",
            field=models.BooleanField(default=False, verbose_name="Miembro gestionado por un administrador"),
        ),
        migrations.AddField(
            model_name="user",
            name="access_token",
            field=models.CharField(blank=True, max_length=64, null=True, unique=True, verbose_name="Token de acceso por link personal"),
        ),
        migrations.AddField(
            model_name="user",
            name="pin_hash",
            field=models.CharField(blank=True, default="", max_length=128, verbose_name="Hash del PIN de respaldo"),
        ),
        migrations.AddField(
            model_name="user",
            name="pin_failed_attempts",
            field=models.PositiveSmallIntegerField(default=0, verbose_name="Intentos fallidos de PIN"),
        ),
        migrations.AddField(
            model_name="user",
            name="pin_locked_until",
            field=models.DateTimeField(blank=True, null=True, verbose_name="PIN bloqueado hasta"),
        ),
    ]
