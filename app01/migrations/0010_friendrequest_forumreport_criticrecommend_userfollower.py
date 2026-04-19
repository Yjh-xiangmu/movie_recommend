# Generated migration for new features

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('app01', '0009_forumcomment_forumpost_forumpostlike'),
    ]

    operations = [
        # 论坛帖子举报表
        migrations.CreateModel(
            name='ForumReport',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('post_id', models.CharField(max_length=16)),
                ('reporter_id', models.CharField(max_length=16)),
                ('reason', models.TextField()),
                ('status', models.IntegerField(default=0)),  # 0=待处理, 1=已处理/忽略, 2=已删除帖子
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        # 用户关注/好友表
        migrations.CreateModel(
            name='UserFollower',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('follower_id', models.CharField(max_length=16)),   # 关注者
                ('following_id', models.CharField(max_length=16)),  # 被关注者
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        # 影评人推荐电影表
        migrations.CreateModel(
            name='CriticRecommend',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('critic_id', models.CharField(max_length=16)),
                ('movie_id', models.CharField(max_length=16)),
                ('reason', models.TextField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        # 好友申请表
        migrations.CreateModel(
            name='FriendRequest',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('from_user_id', models.CharField(max_length=16)),
                ('to_user_id', models.CharField(max_length=16)),
                ('message', models.CharField(max_length=200, blank=True, default='')),
                ('status', models.IntegerField(default=0)),  # 0=待处理, 1=已接受, 2=已拒绝
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
