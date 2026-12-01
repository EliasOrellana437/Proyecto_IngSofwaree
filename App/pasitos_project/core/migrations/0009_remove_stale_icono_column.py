from django.db import migrations


def remove_stale_icono_column(apps, schema_editor):
    table_name = 'core_perfilaventurero'
    connection = schema_editor.connection
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.columns
            WHERE table_schema = DATABASE()
              AND table_name = %s
              AND column_name = 'icono'
            """,
            [table_name],
        )
        if cursor.fetchone()[0]:
            cursor.execute(
                "ALTER TABLE `core_perfilaventurero` DROP COLUMN `icono`"
            )


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0008_alter_perfilaventurero_avatar'),
    ]

    operations = [
        migrations.RunPython(
            remove_stale_icono_column,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
