from django.db import migrations


def remove_stale_progresoleccion_table(apps, schema_editor):
    table_name = 'core_leccionprogreso'
    connection = schema_editor.connection
    if table_name in connection.introspection.table_names():
        schema_editor.execute(
            f"DROP TABLE {schema_editor.quote_name(table_name)}"
        )


class Migration(migrations.Migration):

    atomic = False

    dependencies = [
        ('core', '0009_remove_stale_icono_column'),
    ]

    operations = [
        migrations.RunPython(
            remove_stale_progresoleccion_table,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
