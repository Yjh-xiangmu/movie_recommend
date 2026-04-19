from django.db import models

# Create your models here.
class User(models.Model):
    name = models.CharField(max_length=16, unique=True)
    password = models.CharField(max_length=16)
    age = models.CharField(max_length=16)
    types_interest = models.CharField(max_length=16)
    role = models.IntegerField(default=0)
    credential_img = models.CharField(max_length=1024, null=True, blank=True)
    status = models.IntegerField(default=0)

    @classmethod
    def create(cls, name, password, age, types_interest, role=0, credential_img="", status=0):
        return cls(name=name, password=password, age=age, types_interest=types_interest, role=role,
                   credential_img=credential_img, status=status)

    def __str__(self):
        return self.name


class UserManager(models.Model):
    name = models.CharField(max_length=16, unique=True)
    password = models.CharField(max_length=16)

    @classmethod
    def create(cls, name, password):
        return cls(name=name, password=password)

    def __str__(self):
        return self.name


class Movie(models.Model):
    movie_name = models.CharField(max_length=16)
    movie_rate = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)
    movie_img = models.CharField(max_length=1024)
    brief_introduction = models.TextField()
    area = models.CharField(max_length=1024)
    date = models.CharField(max_length=1024)
    movie_type = models.CharField(max_length=1024)
    likes = models.IntegerField(default=0)
    favorites = models.IntegerField(default=0)

    @classmethod
    def create(cls, movie_name, movie_rate, movie_id, movie_img, brief_introduction, area, date, movie_type):
        return cls(movie_name=movie_name, movie_rate=movie_rate, movie_id=movie_id, movie_img=movie_img,
                   brief_introduction=brief_introduction, area=area, date=date, movie_type=movie_type)

    def __str__(self):
        return self.movie_name


class MovieRating(models.Model):
    movie_id = models.CharField(max_length=1024)
    name = models.CharField(max_length=1024)
    user_id = models.CharField(max_length=16)
    rating = models.CharField(max_length=16)

    @classmethod
    def create(cls, movie_id, name, user_id, rating):
        return cls(movie_id=movie_id, name=name, user_id=user_id, rating=rating)

    def __str__(self):
        return self.movie_id


class BrowseRecords(models.Model):
    user_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)

    @classmethod
    def create(cls, user_id, movie_id):
        return cls(user_id=user_id, movie_id=movie_id)

    def __str__(self):
        return self.user_id


class MovieTv(models.Model):
    movie_name = models.CharField(max_length=16)
    movie_rate = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)
    movie_img = models.CharField(max_length=1024)
    brief_introduction = models.TextField()
    area = models.CharField(max_length=1024)
    date = models.CharField(max_length=1024)
    movie_type = models.CharField(max_length=1024)

    @classmethod
    def create(cls, movie_name, movie_rate, movie_id, movie_img, brief_introduction, area, date, movie_type):
        return cls(movie_name=movie_name, movie_rate=movie_rate, movie_id=movie_id, movie_img=movie_img,
                   brief_introduction=brief_introduction, area=area, date=date, movie_type=movie_type)

    def __str__(self):
        return self.movie_name


class MovieLike(models.Model):
    user_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)

    @classmethod
    def create(cls, user_id, movie_id):
        return cls(user_id=user_id, movie_id=movie_id)

    def __str__(self):
        return f"{self.user_id} like {self.movie_id}"


class MovieFavorite(models.Model):
    user_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)

    @classmethod
    def create(cls, user_id, movie_id):
        return cls(user_id=user_id, movie_id=movie_id)

    def __str__(self):
        return f"{self.user_id} favorite {self.movie_id}"


class MovieComment(models.Model):
    user_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, user_id, movie_id, content):
        return cls(user_id=user_id, movie_id=movie_id, content=content)

    def __str__(self):
        return f"{self.user_id} comment on {self.movie_id}"


class Carousel(models.Model):
    title = models.CharField(max_length=100)
    img_url = models.CharField(max_length=1024)

    @classmethod
    def create(cls, title, img_url):
        return cls(title=title, img_url=img_url)


class Announcement(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, title, content):
        return cls(title=title, content=content)


# ================= 电影论坛模块 =================

class ForumPost(models.Model):
    user_id = models.CharField(max_length=16)
    content = models.TextField()
    image_url = models.CharField(max_length=1024, null=True, blank=True)
    likes = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, user_id, content, image_url=""):
        return cls(user_id=user_id, content=content, image_url=image_url)


class ForumComment(models.Model):
    post_id = models.CharField(max_length=16)
    user_id = models.CharField(max_length=16)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, post_id, user_id, content):
        return cls(post_id=post_id, user_id=user_id, content=content)


class ForumPostLike(models.Model):
    user_id = models.CharField(max_length=16)
    post_id = models.CharField(max_length=16)

    @classmethod
    def create(cls, user_id, post_id):
        return cls(user_id=user_id, post_id=post_id)


# ================= 新增：论坛举报表 =================

class ForumReport(models.Model):
    """帖子举报记录"""
    post_id = models.CharField(max_length=16)
    reporter_id = models.CharField(max_length=16)
    reason = models.TextField()
    # 0=待处理, 1=已忽略(帖子保留), 2=已处理(帖子已删)
    status = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, post_id, reporter_id, reason):
        return cls(post_id=post_id, reporter_id=reporter_id, reason=reason)

    def __str__(self):
        return f"Report on post {self.post_id} by user {self.reporter_id}"


# ================= 新增：用户关注/好友表 =================

class UserFollower(models.Model):
    """用户关注关系"""
    follower_id = models.CharField(max_length=16)   # 关注者
    following_id = models.CharField(max_length=16)  # 被关注者
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, follower_id, following_id):
        return cls(follower_id=follower_id, following_id=following_id)

    def __str__(self):
        return f"User {self.follower_id} follows {self.following_id}"


class FriendRequest(models.Model):
    """好友申请"""
    from_user_id = models.CharField(max_length=16)
    to_user_id = models.CharField(max_length=16)
    message = models.CharField(max_length=200, blank=True, default='')
    # 0=待处理, 1=已接受, 2=已拒绝
    status = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, from_user_id, to_user_id, message=''):
        return cls(from_user_id=from_user_id, to_user_id=to_user_id, message=message)


# ================= 新增：影评人推荐电影 =================

class CriticRecommend(models.Model):
    """影评人推荐某部电影"""
    critic_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, critic_id, movie_id, reason):
        return cls(critic_id=critic_id, movie_id=movie_id, reason=reason)

    def __str__(self):
        return f"Critic {self.critic_id} recommends movie {self.movie_id}"