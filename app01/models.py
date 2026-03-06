from django.db import models

# Create your models here.
class User(models.Model):
    name = models.CharField(max_length=16,unique=True)
    password = models.CharField(max_length=16)
    age = models.CharField(max_length=16)
    types_interest = models.CharField(max_length=16)

    @classmethod
    def create(cls,name,password,age,types_interest):
        return cls(name=name,password=password,age=age,types_interest=types_interest)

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