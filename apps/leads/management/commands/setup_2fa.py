import io

import qrcode
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django_otp.plugins.otp_totp.models import TOTPDevice


class Command(BaseCommand):
    help = "Crea el dispositivo TOTP (segundo factor) de un usuario del admin y muestra el QR."

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument(
            "--reset", action="store_true", help="Borra sus dispositivos TOTP y crea uno nuevo."
        )

    def handle(self, username, reset, **options):
        User = get_user_model()
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist as exc:
            raise CommandError(f"No existe el usuario «{username}».") from exc
        existing = TOTPDevice.objects.filter(user=user)
        if existing.exists() and not reset:
            raise CommandError("Ese usuario ya tiene 2FA. Usa --reset para sustituirlo.")
        existing.delete()
        device = TOTPDevice.objects.create(user=user, name="Aplicación de autenticación")

        qr = qrcode.QRCode(border=1)
        qr.add_data(device.config_url)
        out = io.StringIO()
        qr.print_ascii(out=out, invert=True)
        self.stdout.write("Escanea este código con tu aplicación de autenticación:\n")
        self.stdout.write(out.getvalue())
        self.stdout.write("Si no puedes escanearlo, añade esta URL a mano:")
        self.stdout.write(device.config_url)
        self.stdout.write(
            self.style.WARNING("No compartas este código: quien lo tenga puede generar tus claves.")
        )
