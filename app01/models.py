from django.db import models

# Create your models here.
class User(models.Model):
    name = models.CharField(max_length=16, unique=True)
    password = models.CharField(max_length=16)
    age = models.CharField(max_length=16)
    types_interest = models.CharField(max_length=16)
    # --- 新增的评影人字段 ---
    # 角色状态：0代表普通用户，1代表待审核评影人，2代表已认证评影人
    role = models.IntegerField(default=0)
    # 资格证图片路径，允许为空
    credential_img = models.CharField(max_length=1024, null=True, blank=True)

    # --- 【本次新增：账号状态字段（0代表正常，1代表拉黑/限制登录）】 ---
    status = models.IntegerField(default=0)

    @classmethod
    def create(cls, name, password, age, types_interest, role=0, credential_img="", status=0):
        return cls(name=name, password=password, age=age, types_interest=types_interest, role=role,
                   credential_img=credential_img, status=status)

    def __str__(self):
        return self.name




class UserManager(models.Model):
    name = models.CharField(max_length=16,unique=True)
    password = models.CharField(max_length=16)


    @classmethod
    def create(cls,name,password):
        return cls(name=name,password=password)

    def __str__(self):
        return self.name


# 电影
class Movie(models.Model):
    movie_name = models.CharField(max_length=16)  #电影名字
    movie_rate = models.CharField(max_length=16)  #评分
    movie_id = models.CharField(max_length=16) #电影id
    movie_img = models.CharField(max_length=1024)  #电影图片
    brief_introduction = models.TextField()  #简介
    area = models.CharField(max_length=1024)  #地区
    date = models.CharField(max_length=1024)  #上映时间
    movie_type = models.CharField(max_length=1024)  #类型
    likes = models.IntegerField(default=0)  #点赞数
    favorites = models.IntegerField(default=0)  #收藏数


    @classmethod
    def create(cls,movie_name,movie_rate,movie_id,movie_img,brief_introduction,area,date,movie_type):
        return cls(movie_name=movie_name,movie_rate=movie_rate,movie_id=movie_id,movie_img=movie_img,brief_introduction=brief_introduction,
                   area=area,date=date,movie_type=movie_type)

    def __str__(self):
        return self.movie_name


# 用户电影评分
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



#浏览记录
class BrowseRecords(models.Model):
    user_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)


    @classmethod
    def create(cls,user_id,movie_id):
        return cls(user_id=user_id,movie_id=movie_id)

    def __str__(self):
        return self.user_id




# 电视剧
class MovieTv(models.Model):
    movie_name = models.CharField(max_length=16)  #电影名字
    movie_rate = models.CharField(max_length=16)  #评分
    movie_id = models.CharField(max_length=16) #电影id
    movie_img = models.CharField(max_length=1024)  #电影图片
    brief_introduction = models.TextField()  #简介
    area = models.CharField(max_length=1024)  #地区
    date = models.CharField(max_length=1024)  #上映时间
    movie_type = models.CharField(max_length=1024)  #类型


    @classmethod
    def create(cls,movie_name,movie_rate,movie_id,movie_img,brief_introduction,area,date,movie_type):
        return cls(movie_name=movie_name,movie_rate=movie_rate,movie_id=movie_id,movie_img=movie_img,brief_introduction=brief_introduction,
                   area=area,date=date,movie_type=movie_type)

    def __str__(self):
        return self.movie_name


# 用户电影点赞
class MovieLike(models.Model):
    user_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)


    @classmethod
    def create(cls,user_id,movie_id):
        return cls(user_id=user_id,movie_id=movie_id)

    def __str__(self):
        return f"{self.user_id} like {self.movie_id}"


# 用户电影收藏
class MovieFavorite(models.Model):
    user_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)


    @classmethod
    def create(cls,user_id,movie_id):
        return cls(user_id=user_id,movie_id=movie_id)

    def __str__(self):
        return f"{self.user_id} favorite {self.movie_id}"


# 用户电影评论
class MovieComment(models.Model):
    user_id = models.CharField(max_length=16)
    movie_id = models.CharField(max_length=16)
    content = models.TextField()  # 评论内容
    created_at = models.DateTimeField(auto_now_add=True)  # 评论时间


    @classmethod
    def create(cls,user_id,movie_id,content):
        return cls(user_id=user_id,movie_id=movie_id,content=content)

    def __str__(self):
        return f"{self.user_id} comment on {self.movie_id}"


# 轮播图管理表
class Carousel(models.Model):
    title = models.CharField(max_length=100)
    img_url = models.CharField(max_length=1024)

    @classmethod
    def create(cls, title, img_url):
        return cls(title=title, img_url=img_url)


# 公告管理表
class Announcement(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, title, content):
        return cls(title=title, content=content)
# ================= 电影论坛模块 =================

# 1. 论坛帖子表
class ForumPost(models.Model):
    user_id = models.CharField(max_length=16)
    content = models.TextField()  # 帖子内容
    image_url = models.CharField(max_length=1024, null=True, blank=True)  # 可选：帖子配图
    likes = models.IntegerField(default=0)  # 点赞数
    created_at = models.DateTimeField(auto_now_add=True)  # 发帖时间

    @classmethod
    def create(cls, user_id, content, image_url=""):
        return cls(user_id=user_id, content=content, image_url=image_url)


# 2. 论坛帖子评论表
class ForumComment(models.Model):
    post_id = models.CharField(max_length=16)
    user_id = models.CharField(max_length=16)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def create(cls, post_id, user_id, content):
        return cls(post_id=post_id, user_id=user_id, content=content)


# 3. 论坛帖子点赞记录（防止重复点赞）
class ForumPostLike(models.Model):
    user_id = models.CharField(max_length=16)
    post_id = models.CharField(max_length=16)

    @classmethod
    def create(cls, user_id, post_id):
        return cls(user_id=user_id, post_id=post_id)