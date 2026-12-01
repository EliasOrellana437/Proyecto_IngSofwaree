from django.db import migrations, models


def add_pin_padres_hash_column_if_missing(apps, schema_editor):
    model = apps.get_model('core', 'PerfilAventurero')
    table_name = model._meta.db_table
    connection = schema_editor.connection

    with connection.cursor() as cursor:
        if table_name not in connection.introspection.table_names(cursor):
            return
        columns = {
            column.name
            for column in connection.introspection.get_table_description(cursor, table_name)
        }

    if 'pin_padres_hash' not in columns:
        field = models.CharField(max_length=128, blank=True, default='', editable=False)
        field.contribute_to_class(model, 'pin_padres_hash')
        schema_editor.add_field(model, field)


class Migration(migrations.Migration):

    atomic = False

    dependencies = [
        ('core', '0010_remove_stale_progresoleccion_table'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(
                    add_pin_padres_hash_column_if_missing,
                    reverse_code=migrations.RunPython.noop,
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='perfilaventurero',
                    name='pin_padres_hash',
                    field=models.CharField(
                        blank=True,
                        default='',
                        editable=False,
                        max_length=128,
                    ),
                ),
            ],
        ),
    ]
