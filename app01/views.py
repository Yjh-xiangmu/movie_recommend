from django.shortcuts import render, HttpResponse, redirect
from django.http import JsonResponse
from app01.models import (User, UserManager, Movie, BrowseRecords, MovieRating,
                           MovieLike, MovieFavorite, MovieComment,
                           Carousel, Announcement,
                           ForumPost, ForumComment, ForumPostLike,
                           ForumReport, CriticRecommend)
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


def apply_critic(request):
    current_user = get_current_user(request)
    if not current_user:
        return redirect('/login/')
    if current_user.role == 1:
        return HttpResponse(
            "<script>alert('您的申请正在审核中，请耐心等待！'); window.history.back();</script>")
    if current_user.role == 2:
        return HttpResponse(
            "<script>alert('您已经是认证影评人！'); window.history.back();</script>")
    if request.method == "POST":
        img_file = request.FILES.get("credential_img")
        credential_img_path = ""
        if img_file:
            save_path = os.path.join('static', 'images', 'credentials', img_file.name)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'wb') as f:
                for chunk in img_file.chunks():
                    f.write(chunk)
            credential_img_path = f"/static/images/credentials/{img_file.name}"
        current_user.role = 1
        current_user.credential_img = credential_img_path
        current_user.save()
        return HttpResponse(
            "<script>alert('申请已提交！请等待管理员审核，审核通过后即可使用影评人功能。注意：退出登录后需等审核通过方可重新登录。'); window.location.href='/home/全部/';</script>")
    return render(request, "apply_critic.html", {
        "user_name": current_user.name,
        "current_user": current_user,
    })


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


# ================= 需求4：用户主页 =================

def user_profile(request, user_id):
    current_user = get_current_user(request)
    user_name = current_user.name if current_user else None
    profile_user = User.objects.filter(id=user_id).first()
    if not profile_user:
        return HttpResponse("用户不存在")

    user_posts = ForumPost.objects.filter(user_id=str(user_id)).order_by("-created_at")[:5]
    for post in user_posts:
        post.comment_count = ForumComment.objects.filter(post_id=str(post.id)).count()

    return render(request, "user_profile.html", {
        "profile_user": profile_user,
        "user_name": user_name,
        "current_user": current_user,
        "user_posts": user_posts,
    })