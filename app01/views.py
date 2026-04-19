from django.shortcuts import render, HttpResponse, redirect
from django.http import JsonResponse
from app01.models import (User, UserManager, Movie, BrowseRecords, MovieRating,
                           MovieLike, MovieFavorite, MovieComment,
                           Carousel, Announcement,
                           ForumPost, ForumComment, ForumPostLike,
                           ForumReport, UserFollower, FriendRequest, CriticRecommend)
import time, json, os
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage, InvalidPage
from django.core.signing import BadSignature


# ================= 工具函数 =================

def get_current_user(request):
    """安全获取当前登录用户，未登录返回 None"""
    try:
        name = request.get_signed_cookie("name")
        if name == "123":  # logout 时设置的占位值
            return None
        return User.objects.filter(name=name).first()
    except Exception:
        return None


def login_required_redirect(view_func):
    """简单装饰器：未登录跳转到登录页，游客可浏览不需要登录的页面"""
    def wrapper(request, *args, **kwargs):
        user = get_current_user(request)
        if not user:
            return redirect('/login/')
        return view_func(request, *args, **kwargs)
    return wrapper


# ================= 用户认证 =================

def login(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        user_objs = User.objects.filter(name=name).filter(password=password)

        if user_objs.exists():
            user_obj = user_objs.first()
            if hasattr(user_obj, 'role') and user_obj.role == 1:
                return HttpResponse(
                    "<script>alert('您的评影人账号正在审核中，管理员审核通过后方可登录！'); window.location.href='/login/';</script>")
            if hasattr(user_obj, 'status') and user_obj.status == 1:
                return HttpResponse(
                    "<script>alert('很抱歉，您的账号已被管理员限制登录！如有疑问请联系客服。'); window.location.href='/login/';</script>")
            response = redirect("/home/全部/")
            response.set_signed_cookie("name", name)
            request.session['islogin'] = True
            return response
        else:
            return HttpResponse(
                "<script>alert('用户名或密码错误，请重新输入！'); window.history.back();</script>")
    return render(request, "login.html")


def reg(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        age = request.POST.get("age")
        types_interest = request.POST.get("types_interest")

        # ✅ 需求5：注册时检查用户名唯一性，避免重复导致卡顿/报错
        if User.objects.filter(name=name).exists():
            return HttpResponse(
                "<script>alert('该用户名已被占用，请换一个！'); window.history.back();</script>")

        obj = User.create(name, password, age, types_interest)
        obj.save()
        time.sleep(0.3)
        return redirect("/login/")
    return render(request, "reg.html")


# ✅ 需求5：AJAX 检查用户名是否已存在（前端实时校验）
def check_username(request):
    name = request.GET.get("name", "")
    exists = User.objects.filter(name=name).exists()
    return JsonResponse({"exists": exists})


def reg_critic(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        age = request.POST.get("age")
        types_interest = request.POST.get("types_interest")

        if User.objects.filter(name=name).exists():
            return HttpResponse(
                "<script>alert('该用户名已被占用，请换一个！'); window.history.back();</script>")

        credential_img_path = ""
        img_file = request.FILES.get("credential_img")
        if img_file:
            save_path = os.path.join('static', 'images', 'credentials', img_file.name)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'wb') as f:
                for chunk in img_file.chunks():
                    f.write(chunk)
            credential_img_path = f"/static/images/credentials/{img_file.name}"

        obj = User.create(name, password, age, types_interest, role=1, credential_img=credential_img_path)
        obj.save()
        return redirect("/login/")
    return render(request, "reg_critic.html")


def logout(request):
    response = redirect("/login/")
    response.set_signed_cookie("name", "123")
    return response


# ================= 电影大厅（支持游客浏览） =================

def home(request, movie_type):
    # ✅ 需求1：游客也可浏览，不强制登录
    current_user = get_current_user(request)
    user_name = current_user.name if current_user else None

    carousels = Carousel.objects.all()
    announcements = Announcement.objects.all().order_by("-created_at")

    if movie_type == "全部":
        result = Movie.objects.all()
    else:
        result = Movie.objects.filter(movie_type__icontains=movie_type)

    word = request.GET.get("word")
    if word:
        if movie_type == "全部":
            result = Movie.objects.filter(movie_name__icontains=word)
        else:
            result = Movie.objects.filter(movie_type__icontains=movie_type).filter(movie_name__icontains=word)

    paginator = Paginator(result, 12)
    page = request.GET.get('page')
    try:
        movie_li = paginator.page(page)
    except PageNotAnInteger:
        movie_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        movie_li = paginator.page(paginator.num_pages)

    return render(request, "home.html", {
        "movie_li": movie_li,
        "user_name": user_name,
        "current_user": current_user,
        "movie_type": movie_type,
        "word": word,
        "carousels": carousels,
        "announcements": announcements
    })


# ✅ 需求1：游客可浏览电影详情（但交互功能需登录）
def home_movie_detail(request, id):
    obj = Movie.objects.filter(id=id).first()
    current_user = get_current_user(request)
    user_name = current_user.name if current_user else None

    # 登录用户才记录浏览记录
    if current_user:
        user_id = current_user.id
        ex = BrowseRecords.objects.filter(user_id=user_id).filter(movie_id=id)
        if not ex:
            br_obj = BrowseRecords.create(user_id, id)
            br_obj.save()
        rating_obj = MovieRating.objects.filter(movie_id=id).filter(user_id=user_id).first()
        if rating_obj is None:
            rating_obj = MovieRating.create(id, user_name, user_id, "0")
            rating_obj.save()
        has_liked = MovieLike.objects.filter(user_id=user_id).filter(movie_id=id).exists()
        has_favorited = MovieFavorite.objects.filter(user_id=user_id).filter(movie_id=id).exists()
    else:
        user_id = None
        rating_obj = None
        has_liked = False
        has_favorited = False

    # 获取影评人推荐信息
    critic_recommends = CriticRecommend.objects.filter(movie_id=id).order_by('-created_at')
    for cr in critic_recommends:
        critic = User.objects.filter(id=cr.critic_id).first()
        cr.critic_name = critic.name if critic else "未知影评人"

    # 获取电影评论
    comments = MovieComment.objects.filter(movie_id=id).order_by("-created_at")
    comments_list = list(comments)
    for comment in comments_list:
        user = User.objects.filter(id=comment.user_id).first()
        comment.user_name = user.name if user else "未知用户"
        comment.user_role = user.role if user else 0
        # ✅ 需求8：标记是否是当前用户的评论
        comment.is_mine = (current_user and str(comment.user_id) == str(current_user.id))
    comments_list.sort(key=lambda x: (x.user_role == 2, x.created_at), reverse=True)

    if request.method == "POST":
        if not current_user:
            return redirect('/login/')
        rating = request.POST.get("rating")
        if rating:
            rating_obj.rating = rating
            rating_obj.save()
        comment_content = request.POST.get("comment_content")
        if comment_content:
            comment_obj = MovieComment.create(user_id, id, comment_content)
            comment_obj.save()
        return redirect(f"/home_movie_detail/{id}/")

    return render(request, "home_movie_detail.html", {
        "obj": obj,
        "user_name": user_name,
        "current_user": current_user,
        "rating_obj": rating_obj,
        "has_liked": has_liked,
        "has_favorited": has_favorited,
        "comments": comments_list,
        "critic_recommends": critic_recommends,
    })


# ✅ 需求8：删除自己的电影评论
def delete_movie_comment(request, comment_id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    comment = MovieComment.objects.filter(id=comment_id, user_id=str(current_user.id)).first()
    movie_id = None
    if comment:
        movie_id = comment.movie_id
        comment.delete()
    if movie_id:
        return redirect(f"/home_movie_detail/{movie_id}/")
    return redirect("/home/全部/")


# ================= 影评人推荐电影 =================

# ✅ 需求3：影评人在电影详情页推荐该电影
def critic_recommend_movie(request, movie_id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    if current_user.role != 2:
        return HttpResponse("<script>alert('只有认证影评人才能推荐电影！'); window.history.back();</script>")

    if request.method == "POST":
        reason = request.POST.get("reason", "").strip()
        if reason:
            # 检查是否已推荐过
            exists = CriticRecommend.objects.filter(critic_id=str(current_user.id), movie_id=str(movie_id)).exists()
            if not exists:
                rec = CriticRecommend.create(str(current_user.id), str(movie_id), reason)
                rec.save()
            else:
                # 更新推荐理由
                CriticRecommend.objects.filter(critic_id=str(current_user.id), movie_id=str(movie_id)).update(reason=reason)
    return redirect(f"/home_movie_detail/{movie_id}/")


# ✅ 需求3：影评人推荐的电影专区（前台展示页）
def critic_recommend_list(request):
    current_user = get_current_user(request)
    user_name = current_user.name if current_user else None

    recommends = CriticRecommend.objects.all().order_by('-created_at')
    rec_list = []
    for rec in recommends:
        movie = Movie.objects.filter(id=rec.movie_id).first()
        critic = User.objects.filter(id=rec.critic_id).first()
        if movie and critic:
            rec_list.append({
                'movie': movie,
                'critic_name': critic.name,
                'reason': rec.reason,
                'created_at': rec.created_at,
            })

    return render(request, "critic_recommend_list.html", {
        "rec_list": rec_list,
        "user_name": user_name,
        "current_user": current_user,
    })


# ================= 推荐系统 =================

def home_reco(request):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_name = current_user.name
    user_id = current_user.id

    br_li = BrowseRecords.objects.filter(user_id=user_id)
    movie_type_li = []
    for br in br_li:
        movie = Movie.objects.filter(id=br.movie_id).first()
        if movie:
            movie_type_li.append(movie.movie_type)

    result = []
    for movie_type in list(set(movie_type_li)):
        ex = Movie.objects.filter(movie_type__icontains=movie_type)
        if ex:
            result.extend(ex)
    if len(result) == 0:
        result = Movie.objects.filter(movie_type__icontains=current_user.types_interest)

    paginator = Paginator(result, 12)
    page = request.GET.get('page')
    try:
        movie_li = paginator.page(page)
    except PageNotAnInteger:
        movie_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        movie_li = paginator.page(paginator.num_pages)

    return render(request, "home_reco.html", {"movie_li": movie_li, "user_name": user_name})


def home_rating_reco(request, year):
    current_user = get_current_user(request)
    user_name = current_user.name if current_user else None

    if year == "0":
        result = Movie.objects.all().order_by("-movie_rate")
    else:
        result = Movie.objects.filter(date__contains=year).order_by("-movie_rate")

    paginator = Paginator(result, 12)
    page = request.GET.get('page')
    try:
        movie_li = paginator.page(page)
    except PageNotAnInteger:
        movie_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        movie_li = paginator.page(paginator.num_pages)

    return render(request, "home_rating_reco.html", {"movie_li": movie_li, "user_name": user_name, "year": year})


# ================= 协同过滤算法 =================

from numpy import sqrt
from texttable import Texttable


class CF:
    def __init__(self, movies, ratings, k=5, n=10):
        self.movies = movies
        self.ratings = ratings
        self.k = k
        self.n = n
        self.userDict = {}
        self.ItemUser = {}
        self.neighbors = []
        self.recommandList = []
        self.cost = 0.0

    def recommendByUser(self, userId):
        self.formatRate()
        # ✅ 需求10：用户不在 userDict 中时给出友好提示
        if userId not in self.userDict:
            return False
        self.n = len(self.userDict[userId])
        self.getNearestNeighbor(userId)
        self.getrecommandList(userId)
        return True

    def getrecommandList(self, userId):
        self.recommandList = []
        recommandDict = {}
        for neighbor in self.neighbors:
            movies = self.userDict.get(neighbor[1], [])
            for movie in movies:
                if movie[0] in recommandDict:
                    recommandDict[movie[0]] += neighbor[0]
                else:
                    recommandDict[movie[0]] = neighbor[0]
        for key in recommandDict:
            self.recommandList.append([recommandDict[key], key])
        self.recommandList.sort(reverse=True)
        self.recommandList = self.recommandList[:self.n]

    def formatRate(self):
        self.userDict = {}
        self.ItemUser = {}
        for i in self.ratings:
            temp = (i[1], float(i[2]) / 5)
            if i[0] in self.userDict:
                self.userDict[i[0]].append(temp)
            else:
                self.userDict[i[0]] = [temp]
            if i[1] in self.ItemUser:
                self.ItemUser[i[1]].append(i[0])
            else:
                self.ItemUser[i[1]] = [i[0]]

    def getNearestNeighbor(self, userId):
        neighbors = []
        self.neighbors = []
        for i in self.userDict.get(userId, []):
            for j in self.ItemUser.get(i[0], []):
                if j != userId and j not in neighbors:
                    neighbors.append(j)
        for i in neighbors:
            dist = self.getCost(userId, i)
            self.neighbors.append([dist, i])
        self.neighbors.sort(reverse=True)
        self.neighbors = self.neighbors[:self.k]

    def formatuserDict(self, userId, l):
        user = {}
        for i in self.userDict.get(userId, []):
            user[i[0]] = [i[1], 0]
        for j in self.userDict.get(l, []):
            if j[0] not in user:
                user[j[0]] = [0, j[1]]
            else:
                user[j[0]][1] = j[1]
        return user

    def getCost(self, userId, l):
        user = self.formatuserDict(userId, l)
        x, y, z = 0.0, 0.0, 0.0
        for k, v in user.items():
            x += float(v[0]) * float(v[0])
            y += float(v[1]) * float(v[1])
            z += float(v[0]) * float(v[1])
        if z == 0.0:
            return 0
        return z / sqrt(x * y)

    def showTable(self):
        neighbors_id = [i[1] for i in self.neighbors]
        rows = []
        for item in self.recommandList:
            for i in self.movies:
                if i[0] == item[1]:
                    movie = list(i)
                    fromID = [i for i in self.ItemUser.get(item[1], []) if i in neighbors_id]
                    movie.append(fromID)
                    rows.append(movie)
                    break
        return rows


# ✅ 需求10：修复 KeyError，用户无评分记录时展示兜底推荐
def home_algorithm_reco(request):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_name = current_user.name
    user_id = current_user.id

    movies = []
    for movie in Movie.objects.all():
        movies.append([str(movie.id), movie.movie_name, movie.movie_type])

    ratings = []
    for rating in MovieRating.objects.all():
        ratings.append([rating.user_id, rating.movie_id, rating.rating])

    result = []
    try:
        demo = CF(movies, ratings, k=20)
        success = demo.recommendByUser(str(user_id))
        if success:
            li = demo.showTable()
            for i in li:
                obj = Movie.objects.filter(id=i[0]).first()
                if obj:
                    result.append(obj)
    except Exception as e:
        print(f"CF算法异常: {e}")

    # 兜底：没有推荐结果时，按兴趣类型推荐
    if not result:
        result = list(Movie.objects.filter(movie_type__icontains=current_user.types_interest)[:20])
    if not result:
        result = list(Movie.objects.all().order_by('-id')[:20])

    paginator = Paginator(result[:20], 12)
    page = request.GET.get('page')
    try:
        movie_li = paginator.page(page)
    except PageNotAnInteger:
        movie_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        movie_li = paginator.page(paginator.num_pages)

    return render(request, "home_algorithm_reco.html", {"movie_li": movie_li, "user_name": user_name})


def home_my_browse(request):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_id = current_user.id
    br_li = BrowseRecords.objects.filter(user_id=user_id)
    movie_id_li = [br.movie_id for br in br_li]
    result = Movie.objects.filter(id__in=movie_id_li)
    paginator = Paginator(result, 12)
    page = request.GET.get('page')
    try:
        movie_li = paginator.page(page)
    except PageNotAnInteger:
        movie_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_my_browse.html", {"movie_li": movie_li, "user_name": current_user.name})


# ================= 点赞/收藏 =================

def movie_like(request, id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_id = current_user.id
    ex = MovieLike.objects.filter(user_id=user_id).filter(movie_id=id)
    if not ex:
        MovieLike.create(user_id, id).save()
        movie_obj = Movie.objects.filter(id=id).first()
        if movie_obj:
            movie_obj.likes += 1
            movie_obj.save()
    return redirect(f"/home_movie_detail/{id}/")


def movie_unlike(request, id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_id = current_user.id
    ex = MovieLike.objects.filter(user_id=user_id).filter(movie_id=id)
    if ex:
        ex.delete()
        movie_obj = Movie.objects.filter(id=id).first()
        if movie_obj and movie_obj.likes > 0:
            movie_obj.likes -= 1
            movie_obj.save()
    return redirect(f"/home_movie_detail/{id}/")


def movie_favorite(request, id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_id = current_user.id
    ex = MovieFavorite.objects.filter(user_id=user_id).filter(movie_id=id)
    if not ex:
        MovieFavorite.create(user_id, id).save()
        movie_obj = Movie.objects.filter(id=id).first()
        if movie_obj:
            movie_obj.favorites += 1
            movie_obj.save()
    return redirect(f"/home_movie_detail/{id}/")


def movie_unfavorite(request, id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_id = current_user.id
    ex = MovieFavorite.objects.filter(user_id=user_id).filter(movie_id=id)
    if ex:
        ex.delete()
        movie_obj = Movie.objects.filter(id=id).first()
        if movie_obj and movie_obj.favorites > 0:
            movie_obj.favorites -= 1
            movie_obj.save()
    return redirect(f"/home_movie_detail/{id}/")


def home_my_favorites(request):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_id = current_user.id
    favorite_li = MovieFavorite.objects.filter(user_id=user_id)
    movie_id_li = [f.movie_id for f in favorite_li]
    result = Movie.objects.filter(id__in=movie_id_li)
    paginator = Paginator(result, 12)
    page = request.GET.get('page')
    try:
        movie_li = paginator.page(page)
    except PageNotAnInteger:
        movie_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_my_favorites.html", {"movie_li": movie_li, "user_name": current_user.name})


def home_my_likes(request):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_id = current_user.id
    like_li = MovieLike.objects.filter(user_id=user_id)
    movie_id_li = [l.movie_id for l in like_li]
    result = Movie.objects.filter(id__in=movie_id_li)
    paginator = Paginator(result, 12)
    page = request.GET.get('page')
    try:
        movie_li = paginator.page(page)
    except PageNotAnInteger:
        movie_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_my_likes.html", {"movie_li": movie_li, "user_name": current_user.name})


# ================= 数据可视化（管理员） =================

def login_manager(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        user_objs = UserManager.objects.filter(name=name).filter(password=password)
        if user_objs.exists():
            response = redirect("/home_manager/")
            response.set_signed_cookie("name_manager", name)
            request.session['islogin'] = True
            return response
    return render(request, "login_manager.html")


def reg_manager(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        obj = UserManager.create(name, password)
        obj.save()
        time.sleep(0.5)
        return redirect("/login_manager/")
    return render(request, "reg_manager.html")


def home_manager(request):
    user_name = request.get_signed_cookie("name_manager")
    result = User.objects.all()
    paginator = Paginator(result, 10)
    page = request.GET.get('page')
    try:
        user_li = paginator.page(page)
    except PageNotAnInteger:
        user_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        user_li = paginator.page(paginator.num_pages)
    return render(request, "home_manager.html", {"user_li": user_li, "user_name": user_name})


def manager_add_user(request):
    user_name = request.get_signed_cookie("name_manager")
    if request.method == "POST":
        name = request.POST.get('name')
        password = request.POST.get('password')
        age = request.POST.get('age')
        types_interest = request.POST.get('types_interest')
        obj = User.create(name, password, age, types_interest)
        obj.save()
        time.sleep(0.5)
        return redirect("/home_manager/")
    return render(request, "manager_add_user.html", {"user_name": user_name})


def manager_del_user(request, id):
    User.objects.filter(id=id).first().delete()
    return redirect("/home_manager/")


def manager_edit_user(request, id):
    user_name = request.get_signed_cookie("name_manager")
    obj = User.objects.filter(id=id).first()
    if request.method == "POST":
        obj.name = request.POST.get('name')
        obj.password = request.POST.get('password')
        obj.age = request.POST.get('age')
        obj.types_interest = request.POST.get('types_interest')
        obj.save()
        return redirect("/home_manager/")
    return render(request, "manager_edit_user.html", {"obj": obj, "user_name": user_name})


def home_manager_movie(request):
    user_name = request.get_signed_cookie("name_manager")
    result = Movie.objects.all()
    paginator = Paginator(result, 10)
    page = request.GET.get('page')
    try:
        movie_li = paginator.page(page)
    except PageNotAnInteger:
        movie_li = paginator.page(1)
    except InvalidPage:
        return HttpResponse('找不到页面的内容')
    except EmptyPage:
        movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_manager_movie.html", {"movie_li": movie_li, "user_name": user_name})


def manager_add_movie(request):
    user_name = request.get_signed_cookie("name_manager")
    if request.method == "POST":
        obj = Movie.create(
            request.POST.get('movie_name'), request.POST.get('movie_rate'),
            request.POST.get('movie_id'), request.POST.get('movie_img'),
            request.POST.get('brief_introduction'), request.POST.get('area'),
            request.POST.get('date'), request.POST.get('movie_type')
        )
        obj.save()
        time.sleep(0.5)
        return redirect("/home_manager_movie/")
    return render(request, "manager_add_movie.html", {"user_name": user_name})


def manager_del_movie(request, id):
    Movie.objects.filter(id=id).first().delete()
    return redirect("/home_manager_movie/")


def manager_edit_movie(request, id):
    user_name = request.get_signed_cookie("name_manager")
    obj = Movie.objects.filter(id=id).first()
    if request.method == "POST":
        obj.movie_name = request.POST.get('movie_name')
        obj.movie_rate = request.POST.get('movie_rate')
        obj.movie_id = request.POST.get('movie_id')
        obj.movie_img = request.POST.get('movie_img')
        obj.brief_introduction = request.POST.get('brief_introduction')
        obj.area = request.POST.get('area')
        obj.date = request.POST.get('date')
        obj.movie_type = request.POST.get('movie_type')
        obj.save()
        return redirect("/home_manager_movie/")
    return render(request, "manager_edit_movie.html", {"obj": obj, "user_name": user_name})


def home_manager_echars_type(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request, "home_manager_echars_type.html", {"user_name": user_name})


import copy


def type_data(request):
    li = Movie.objects.all()
    rows = []
    for i in li:
        rows.extend(i.movie_type.split("|"))
    rows2 = list(set(copy.deepcopy(rows)))
    dic = {row2: 0 for row2 in rows2}
    for row in rows:
        try:
            dic[row] += 1
        except:
            pass
    result = [{"name": f"{k}:{v}", "value": v} for k, v in dic.items()]
    return HttpResponse(json.dumps(result))


def home_manager_echars_rate(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request, "home_manager_echars_rate.html", {"user_name": user_name})


def _build_rate_dic(li):
    dic = {"0-1": 0, "1-2": 0, "2-3": 0, "3-4": 0, "4-5": 0,
           "5-6": 0, "6-7": 0, "7-8": 0, "8-9": 0, "9-10": 0}
    for i in li:
        try:
            r = float(i.movie_rate)
            for start in range(0, 10):
                if start <= r < start + 1:
                    dic[f"{start}-{start + 1}"] += 1
                    break
        except:
            continue
    return dic


def rate_data(request, movie_type):
    li = Movie.objects.all() if movie_type == "all" else Movie.objects.filter(movie_type__icontains=movie_type)
    dic = _build_rate_dic(li)
    result = [{"name": k, "value": v} for k, v in dic.items()]
    return HttpResponse(json.dumps(result))


def home_manager_echars_rate2(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request, "home_manager_echars_rate2.html", {"user_name": user_name})


def rate_data2(request, movie_type):
    li = Movie.objects.all() if movie_type == "all" else Movie.objects.filter(movie_type__icontains=movie_type)
    dic2 = _build_rate_dic(li)
    dic = {"categories": list(dic2.keys()), "data": [float(v) for v in dic2.values()]}
    return HttpResponse(json.dumps(dic))


def home_manager_echars_area(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request, "home_manager_echars_area.html", {"user_name": user_name})


def area_data(request):
    li = Movie.objects.all()
    rows = []
    for i in li:
        for ls in i.area.split("/"):
            rows.append(ls.strip())
    dic = {row: 0 for row in rows}
    for i in li:
        try:
            dic[i.area] += 1
        except:
            pass
    li2 = sorted(dic.items(), key=lambda x: x[1], reverse=True)
    dic2 = {i2[0]: i2[1] for i2 in li2[1:21]}
    result = [{"name": k, "value": v} for k, v in dic2.items()]
    return HttpResponse(json.dumps(result))


def home_manager_echars_date(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request, "home_manager_echars_date.html", {"user_name": user_name})


def date_data(request):
    dic = {"categories": [str(i) for i in range(1940, 2026)], "data": []}
    for year in dic["categories"]:
        num = len(Movie.objects.filter(date__contains=year))
        dic["data"].append(num)
    return HttpResponse(json.dumps(dic))


def logout_manager(request):
    response = redirect("/login_manager/")
    response.set_signed_cookie("name_manager", "123")
    return response


def home_manager_critic_audit(request):
    user_name = request.get_signed_cookie("name_manager")
    pending_critics = User.objects.filter(role=1)
    return render(request, "manager_critic_audit.html", {"pending_critics": pending_critics, "user_name": user_name})


def manager_approve_critic(request, id):
    user = User.objects.filter(id=id).first()
    if user:
        user.role = 2
        user.save()
    return redirect("/home_manager_critic_audit/")


def manager_reject_critic(request, id):
    user = User.objects.filter(id=id).first()
    if user:
        user.role = 0
        user.save()
    return redirect("/home_manager_critic_audit/")


def manager_ban_user(request, id):
    user = User.objects.filter(id=id).first()
    if user:
        user.status = 1
        user.save()
    return redirect("/home_manager/")


def manager_unban_user(request, id):
    user = User.objects.filter(id=id).first()
    if user:
        user.status = 0
        user.save()
    return redirect("/home_manager/")


def home_manager_sys(request):
    user_name = request.get_signed_cookie("name_manager")
    carousels = Carousel.objects.all()
    announcements = Announcement.objects.all().order_by("-created_at")
    return render(request, "home_manager_sys.html",
                  {"carousels": carousels, "announcements": announcements, "user_name": user_name})


def manager_add_announcement(request):
    user_name = request.get_signed_cookie("name_manager")
    if request.method == "POST":
        Announcement.create(request.POST.get("title"), request.POST.get("content")).save()
        return redirect("/home_manager_sys/")
    return render(request, "manager_sys_form.html", {"type": "announcement", "action": "add", "user_name": user_name})


def manager_edit_announcement(request, id):
    user_name = request.get_signed_cookie("name_manager")
    obj = Announcement.objects.filter(id=id).first()
    if request.method == "POST":
        obj.title = request.POST.get("title")
        obj.content = request.POST.get("content")
        obj.save()
        return redirect("/home_manager_sys/")
    return render(request, "manager_sys_form.html",
                  {"type": "announcement", "action": "edit", "obj": obj, "user_name": user_name})


def manager_del_announcement(request, id):
    Announcement.objects.filter(id=id).first().delete()
    return redirect("/home_manager_sys/")


def manager_add_carousel(request):
    user_name = request.get_signed_cookie("name_manager")
    if request.method == "POST":
        title = request.POST.get("title")
        img_file = request.FILES.get("img_url")
        img_url = ""
        if img_file:
            save_path = os.path.join('static', 'images', 'carousel', img_file.name)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'wb') as f:
                for chunk in img_file.chunks():
                    f.write(chunk)
            img_url = f"/static/images/carousel/{img_file.name}"
        Carousel.create(title, img_url).save()
        return redirect("/home_manager_sys/")
    return render(request, "manager_sys_form.html", {"type": "carousel", "action": "add", "user_name": user_name})


def manager_edit_carousel(request, id):
    user_name = request.get_signed_cookie("name_manager")
    obj = Carousel.objects.filter(id=id).first()
    if request.method == "POST":
        obj.title = request.POST.get("title")
        img_file = request.FILES.get("img_url")
        if img_file:
            save_path = os.path.join('static', 'images', 'carousel', img_file.name)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'wb') as f:
                for chunk in img_file.chunks():
                    f.write(chunk)
            obj.img_url = f"/static/images/carousel/{img_file.name}"
        obj.save()
        return redirect("/home_manager_sys/")
    return render(request, "manager_sys_form.html",
                  {"type": "carousel", "action": "edit", "obj": obj, "user_name": user_name})


def manager_del_carousel(request, id):
    Carousel.objects.filter(id=id).first().delete()
    return redirect("/home_manager_sys/")


# ================= 论坛 =================

def forum_index(request):
    current_user = get_current_user(request)
    # ✅ 需求1：游客可浏览论坛，但不能发帖
    user_name = current_user.name if current_user else None

    if request.method == "POST":
        if not current_user:
            return redirect('/login/')
        content = request.POST.get("content")
        img_file = request.FILES.get("image")
        img_url = ""
        if img_file:
            save_path = os.path.join('static', 'images', 'forum', img_file.name)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'wb') as f:
                for chunk in img_file.chunks():
                    f.write(chunk)
            img_url = f"/static/images/forum/{img_file.name}"
        if content:
            post = ForumPost.create(str(current_user.id), content, img_url)
            post.save()
        return redirect("/forum_index/")

    posts = ForumPost.objects.all().order_by("-created_at")
    posts_list = list(posts)
    for post in posts_list:
        author = User.objects.filter(id=post.user_id).first()
        post.author_name = author.name if author else "未知用户"
        post.author_role = author.role if author else 0
        post.has_liked = (current_user and
                          ForumPostLike.objects.filter(user_id=str(current_user.id), post_id=str(post.id)).exists())
        post.comment_count = ForumComment.objects.filter(post_id=str(post.id)).count()
        # ✅ 需求2：是否已举报
        post.has_reported = (current_user and
                              ForumReport.objects.filter(post_id=str(post.id),
                                                          reporter_id=str(current_user.id)).exists())

    paginator = Paginator(posts_list, 10)
    page = request.GET.get('page')
    try:
        post_page = paginator.page(page)
    except PageNotAnInteger:
        post_page = paginator.page(1)
    except (EmptyPage, InvalidPage):
        post_page = paginator.page(paginator.num_pages)

    return render(request, "forum_index.html",
                  {"post_page": post_page, "user_name": user_name, "current_user": current_user})


def forum_post_detail(request, post_id):
    current_user = get_current_user(request)
    user_name = current_user.name if current_user else None

    post = ForumPost.objects.filter(id=post_id).first()
    author = User.objects.filter(id=post.user_id).first()
    post.author_name = author.name if author else "未知"
    post.author_role = author.role if author else 0
    post.has_liked = (current_user and
                      ForumPostLike.objects.filter(user_id=str(current_user.id), post_id=str(post.id)).exists())
    post.has_reported = (current_user and
                          ForumReport.objects.filter(post_id=str(post.id),
                                                      reporter_id=str(current_user.id)).exists())

    if request.method == "POST":
        if not current_user:
            return redirect('/login/')
        content = request.POST.get("content")
        if content:
            ForumComment.create(str(post.id), str(current_user.id), content).save()
        return redirect(f"/forum_post_detail/{post.id}/")

    comments = ForumComment.objects.filter(post_id=str(post.id)).order_by("-created_at")
    comments_list = list(comments)
    for comment in comments_list:
        c_author = User.objects.filter(id=comment.user_id).first()
        comment.author_name = c_author.name if c_author else "未知"
        comment.author_role = c_author.role if c_author else 0
        # ✅ 需求8：标记是否是自己的评论
        comment.is_mine = (current_user and str(comment.user_id) == str(current_user.id))
    comments_list.sort(key=lambda x: (x.author_role == 2, x.created_at), reverse=True)

    return render(request, "forum_post_detail.html",
                  {"post": post, "comments": comments_list, "user_name": user_name, "current_user": current_user})


def forum_like_post(request, post_id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    ex = ForumPostLike.objects.filter(user_id=str(current_user.id), post_id=str(post_id))
    post = ForumPost.objects.filter(id=post_id).first()
    if ex:
        ex.delete()
        if post and post.likes > 0:
            post.likes -= 1
            post.save()
    else:
        ForumPostLike.create(str(current_user.id), str(post_id)).save()
        if post:
            post.likes += 1
            post.save()
    referer = request.META.get('HTTP_REFERER', '/forum_index/')
    return redirect(referer)


# ✅ 需求2：举报帖子
def forum_report_post(request, post_id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    if request.method == "POST":
        reason = request.POST.get("reason", "").strip()
        if reason:
            exists = ForumReport.objects.filter(post_id=str(post_id), reporter_id=str(current_user.id)).exists()
            if not exists:
                ForumReport.create(str(post_id), str(current_user.id), reason).save()
    referer = request.META.get('HTTP_REFERER', '/forum_index/')
    return redirect(referer)


# ✅ 需求2：后台管理员查看举报列表
def home_manager_reports(request):
    user_name = request.get_signed_cookie("name_manager")
    reports = ForumReport.objects.filter(status=0).order_by("-created_at")
    for report in reports:
        reporter = User.objects.filter(id=report.reporter_id).first()
        post = ForumPost.objects.filter(id=report.post_id).first()
        report.reporter_name = reporter.name if reporter else "未知"
        report.post_content = (post.content[:50] + '...') if post else "帖子已删除"
        report.post_exists = post is not None
    return render(request, "manager_reports.html", {"reports": reports, "user_name": user_name})


# 管理员忽略举报（帖子保留）
def manager_ignore_report(request, report_id):
    report = ForumReport.objects.filter(id=report_id).first()
    if report:
        report.status = 1
        report.save()
    return redirect("/home_manager_reports/")


# 管理员删除举报帖子
def manager_delete_reported_post(request, report_id):
    report = ForumReport.objects.filter(id=report_id).first()
    if report:
        # 删除帖子及相关数据
        ForumPost.objects.filter(id=report.post_id).delete()
        ForumComment.objects.filter(post_id=report.post_id).delete()
        ForumPostLike.objects.filter(post_id=report.post_id).delete()
        ForumReport.objects.filter(post_id=report.post_id).update(status=2)
    return redirect("/home_manager_reports/")


# ✅ 需求8：删除论坛帖子评论（自己的）
def delete_forum_comment(request, comment_id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    comment = ForumComment.objects.filter(id=comment_id, user_id=str(current_user.id)).first()
    post_id = None
    if comment:
        post_id = comment.post_id
        comment.delete()
    if post_id:
        return redirect(f"/forum_post_detail/{post_id}/")
    return redirect("/forum_index/")


def home_my_posts(request):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    user_name = current_user.name
    my_posts = ForumPost.objects.filter(user_id=str(current_user.id)).order_by("-created_at")
    for post in my_posts:
        post.comment_count = ForumComment.objects.filter(post_id=str(post.id)).count()
    return render(request, "home_my_posts.html", {"user_name": user_name, "my_posts": my_posts})


def delete_my_post(request, post_id):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    post = ForumPost.objects.filter(id=post_id, user_id=str(current_user.id)).first()
    if post:
        post.delete()
        ForumComment.objects.filter(post_id=str(post_id)).delete()
        ForumPostLike.objects.filter(post_id=str(post_id)).delete()
        ForumReport.objects.filter(post_id=str(post_id)).delete()
    return redirect("/home_my_posts/")


# ================= 需求4：关注/好友系统 =================

def user_profile(request, user_id):
    """查看用户主页"""
    current_user = get_current_user(request)
    user_name = current_user.name if current_user else None
    profile_user = User.objects.filter(id=user_id).first()
    if not profile_user:
        return HttpResponse("用户不存在")

    # 关注统计
    following_count = UserFollower.objects.filter(follower_id=str(user_id)).count()
    followers_count = UserFollower.objects.filter(following_id=str(user_id)).count()
    is_following = (current_user and
                    UserFollower.objects.filter(follower_id=str(current_user.id),
                                                following_id=str(user_id)).exists())
    # 好友申请状态
    friend_status = None
    if current_user and str(current_user.id) != str(user_id):
        req = FriendRequest.objects.filter(
            from_user_id=str(current_user.id), to_user_id=str(user_id)
        ).first()
        if req:
            friend_status = req.status  # 0=待处理, 1=已接受, 2=已拒绝

    # 该用户的帖子
    user_posts = ForumPost.objects.filter(user_id=str(user_id)).order_by("-created_at")[:5]
    for post in user_posts:
        post.comment_count = ForumComment.objects.filter(post_id=str(post.id)).count()

    return render(request, "user_profile.html", {
        "profile_user": profile_user,
        "user_name": user_name,
        "current_user": current_user,
        "following_count": following_count,
        "followers_count": followers_count,
        "is_following": is_following,
        "friend_status": friend_status,
        "user_posts": user_posts,
    })


def follow_user(request, user_id):
    """关注/取消关注用户"""
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    if str(current_user.id) == str(user_id):
        return redirect(f"/user_profile/{user_id}/")

    ex = UserFollower.objects.filter(follower_id=str(current_user.id), following_id=str(user_id))
    if ex:
        ex.delete()  # 取消关注
    else:
        UserFollower.create(str(current_user.id), str(user_id)).save()  # 关注

    referer = request.META.get('HTTP_REFERER', f'/user_profile/{user_id}/')
    return redirect(referer)


def send_friend_request(request, user_id):
    """发送好友申请"""
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    if str(current_user.id) == str(user_id):
        return redirect(f"/user_profile/{user_id}/")

    # 检查是否已发送过（且未被拒绝）
    exists = FriendRequest.objects.filter(
        from_user_id=str(current_user.id), to_user_id=str(user_id), status=0
    ).exists()
    if not exists:
        msg = request.POST.get("message", "") if request.method == "POST" else ""
        FriendRequest.create(str(current_user.id), str(user_id), msg).save()

    return redirect(f"/user_profile/{user_id}/")


def my_friend_requests(request):
    """我收到的好友申请"""
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')

    # 收到的申请
    received = FriendRequest.objects.filter(to_user_id=str(current_user.id), status=0).order_by("-created_at")
    for req in received:
        from_user = User.objects.filter(id=req.from_user_id).first()
        req.from_user_name = from_user.name if from_user else "未知用户"
        req.from_user_role = from_user.role if from_user else 0
        req.from_user_obj = from_user

    # 我关注的人
    following_list = UserFollower.objects.filter(follower_id=str(current_user.id))
    following_users = []
    for f in following_list:
        u = User.objects.filter(id=f.following_id).first()
        if u:
            following_users.append(u)

    # 关注我的人
    followers_list = UserFollower.objects.filter(following_id=str(current_user.id))
    follower_users = []
    for f in followers_list:
        u = User.objects.filter(id=f.follower_id).first()
        if u:
            follower_users.append(u)

    return render(request, "my_friends.html", {
        "user_name": current_user.name,
        "current_user": current_user,
        "received_requests": received,
        "following_users": following_users,
        "follower_users": follower_users,
    })


def handle_friend_request(request, req_id, action):
    """处理好友申请 action: accept / reject"""
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    req = FriendRequest.objects.filter(id=req_id, to_user_id=str(current_user.id)).first()
    if req:
        if action == "accept":
            req.status = 1
            req.save()
            # 互相关注
            if not UserFollower.objects.filter(follower_id=str(current_user.id),
                                                following_id=req.from_user_id).exists():
                UserFollower.create(str(current_user.id), req.from_user_id).save()
            if not UserFollower.objects.filter(follower_id=req.from_user_id,
                                                following_id=str(current_user.id)).exists():
                UserFollower.create(req.from_user_id, str(current_user.id)).save()
        elif action == "reject":
            req.status = 2
            req.save()
    return redirect("/my_friend_requests/")