# Generated migration for RepoGraph models

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Project',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('github_url', models.URLField(unique=True)),
                ('repo_name', models.CharField(max_length=255)),
                ('repo_owner', models.CharField(max_length=255)),
                ('branch', models.CharField(default='main', max_length=255)),
                ('commit_hash', models.CharField(max_length=40)),
                ('status', models.CharField(choices=[('pending', 'Pending'), ('cloning', 'Cloning'), ('parsing', 'Parsing'), ('analyzing', 'Analyzing'), ('complete', 'Complete'), ('failed', 'Failed')], default='pending', max_length=20)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('completed_at', models.DateTimeField(blank=True, null=True)),
                ('error_message', models.TextField(blank=True, null=True)),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='FileNode',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('file_path', models.CharField(max_length=512)),
                ('file_type', models.CharField(choices=[('frontend', 'Frontend'), ('backend', 'Backend'), ('config', 'Config'), ('model', 'Model'), ('other', 'Other')], default='other', max_length=20)),
                ('content', models.TextField()),
                ('content_hash', models.CharField(max_length=64)),
                ('line_count', models.IntegerField(default=0)),
                ('ai_purpose', models.TextField(blank=True, null=True)),
                ('ai_logic_flow', models.TextField(blank=True, null=True)),
                ('ai_external_calls', models.JSONField(default=list)),
                ('ai_complexity_score', models.IntegerField(blank=True, null=True)),
                ('ai_analyzed_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('project', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='files', to='core.project')),
            ],
        ),
        migrations.CreateModel(
            name='Dependency',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('dependency_type', models.CharField(choices=[('import', 'Import'), ('api_call', 'API Call'), ('bridge', 'Bridge')], default='import', max_length=20)),
                ('line_number', models.IntegerField(blank=True, null=True)),
                ('confidence', models.FloatField(default=1.0)),
                ('project', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dependencies', to='core.project')),
                ('source_file', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='outward_dependencies', to='core.filenode')),
                ('target_file', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='inward_dependencies', to='core.filenode')),
            ],
        ),
        migrations.AddIndex(
            model_name='filenode',
            index=models.Index(fields=['project', 'file_type'], name='core_fileno_project_idx'),
        ),
        migrations.AddIndex(
            model_name='filenode',
            index=models.Index(fields=['content_hash'], name='core_fileno_content_idx'),
        ),
        migrations.AlterUniqueTogether(
            name='filenode',
            unique_together={('project', 'file_path')},
        ),
        migrations.AddIndex(
            model_name='dependency',
            index=models.Index(fields=['project', 'dependency_type'], name='core_depend_project_idx'),
        ),
        migrations.AlterUniqueTogether(
            name='dependency',
            unique_together={('source_file', 'target_file', 'dependency_type')},
        ),
    ]
