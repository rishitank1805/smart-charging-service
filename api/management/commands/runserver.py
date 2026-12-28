from django.core.management.commands.runserver import Command as RunServerCommand

from api.constants import DEFAULT_PORT


class Command(RunServerCommand):
    default_port = str(DEFAULT_PORT)
