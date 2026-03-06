from django.shortcuts import render, HttpResponse, redirect
from app01.models import User, UserManager,Movie,BrowseRecords,MovieRating,MovieLike,MovieFavorite,MovieComment
import time,json
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage, InvalidPage


# 用户登录
def login(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        user_objs = User.objects.filter(name=name).filter(password=password)
        if user_objs.exists():
            user_obj = user_objs.first()
            response = redirect("/home/全部/")
            response.set_signed_cookie("name", name)
            request.session['islogin'] = True
            return response
    return render(request, "login.html")


# 用户注册
def reg(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        age = request.POST.get("age")
        types_interest = request.POST.get("types_interest")

        obj = User.create(name, password, age, types_interest)
        obj.save()
        time.sleep(0.5)
        return redirect("/login/")
    return render(request, "reg.html")


# 电影大厅
def home(request,movie_type):
    user_name = request.get_signed_cookie("name")

    if movie_type == "全部":  # 全部
        result = Movie.objects.all()
        print(len(result))
    else:
        result = Movie.objects.filter(movie_type__icontains=movie_type)

    word = request.GET.get("word")
    if word:
        if movie_type == "全部":  #全部
            result = Movie.objects.filter(movie_name__icontains=word)
            print(len(result))
        else:
            result = Movie.objects.filter(movie_type__icontains=movie_type).filter(movie_name__icontains=word)

    # result = Movie.objects.all()
    paginator = Paginator(result, 12)

    if request.method == "GET":
        page = request.GET.get('page')
        try:
            movie_li = paginator.page(page)
        except PageNotAnInteger:
            movie_li = paginator.page(1)
        except InvalidPage:
            return HttpResponse('找不到页面的内容')
        except EmptyPage:
            movie_li = paginator.page(paginator.num_pages)
    return render(request, "home.html", {"movie_li": movie_li, "user_name": user_name,"movie_type":movie_type,"word":word})


#详情页
def home_movie_detail(request,id):
    obj = Movie.objects.filter(id=id).first()
    user_name = request.get_signed_cookie("name")
    user_id = User.objects.filter(name=user_name).first().id
    ex = BrowseRecords.objects.filter(user_id=user_id).filter(movie_id=id)
    if ex:
        pass
    else:
        br_obj = BrowseRecords.create(user_id,id)
        br_obj.save()

    rating_obj = MovieRating.objects.filter(movie_id=id).filter(user_id=user_id).first()
    print("rating_obj----",rating_obj)
    if rating_obj == None:
        rating_obj = MovieRating.create(id, user_name, user_id, "0")
        rating_obj.save()
    print(rating_obj)
    
    # 检查用户是否已经点赞和收藏
    has_liked = MovieLike.objects.filter(user_id=user_id).filter(movie_id=id).exists()
    has_favorited = MovieFavorite.objects.filter(user_id=user_id).filter(movie_id=id).exists()
    
    # 获取电影的评论
    comments = MovieComment.objects.filter(movie_id=id).order_by("-created_at")
    # 为每个评论添加用户名
    for comment in comments:
        user = User.objects.filter(id=comment.user_id).first()
        comment.user_name = user.name if user else "未知用户"
    
    if request.method == "POST":
        # 处理评分提交
        rating = request.POST.get("rating")
        if rating:
            print(rating)
            rating_obj.rating = rating
            rating_obj.save()
        
        # 处理评论提交
        comment_content = request.POST.get("comment_content")
        if comment_content:
            # 创建评论记录
            comment_obj = MovieComment.create(user_id, id, comment_content)
            comment_obj.save()
        
        return redirect(f"/home_movie_detail/{id}/")
    return render(request,"home_movie_detail.html",{"obj":obj,"user_name":user_name,"rating_obj":rating_obj,"has_liked":has_liked,"has_favorited":has_favorited,"comments":comments})


def home_reco(request):
    user_name = request.get_signed_cookie("name")
    user_obj = User.objects.filter(name=user_name).first() #获取当前用户
    user_id = user_obj.id
    print("user_id",user_id)
    br_li = BrowseRecords.objects.filter(user_id=user_id)
    print("br_li",br_li)
    movie_type_li = []
    for br in br_li:
        print("br",br)
        print("br.movie_id",br.movie_id)
        movie_type = Movie.objects.filter(id=br.movie_id).first().movie_type
        movie_type_li.append(movie_type)
    print(movie_type_li)
    # result = Movie.objects.filter(movie_type__in=movie_type_li) #获取浏览记录同类型电影
    result = []#获取浏览记录同类型电影
    for movie_type in list(set(movie_type_li)):
        ex = Movie.objects.filter(movie_type__icontains=movie_type)
        if ex:
            result.extend(ex)
    if len(result) == 0:#若没有浏览记录 根据注册时的兴趣分类推荐
        result = Movie.objects.filter(movie_type__icontains=user_obj.types_interest)
    paginator = Paginator(result, 12)

    if request.method == "GET":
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


#评分推荐
def home_rating_reco(request,year):
    print("year----",year)
    user_name = request.get_signed_cookie("name")
    if year == "0":  #全部
        result = Movie.objects.all().order_by("-movie_rate")
    elif year == "2022":
        result = Movie.objects.filter(date__contains=year).order_by("-movie_rate")
    elif year == "2021":
        result = Movie.objects.filter(date__contains=year).order_by("-movie_rate")
    elif year == "2020":
        result = Movie.objects.filter(date__contains=year).order_by("-movie_rate")
    elif year == "2019":
        result = Movie.objects.filter(date__contains=year).order_by("-movie_rate")
    elif year == "2018":
        result = Movie.objects.filter(date__contains=year).order_by("-movie_rate")
    elif year == "2017":
        result = Movie.objects.exclude(date__icontains="2022").exclude(date__icontains="2021").exclude(date__icontains="2020").exclude(date__icontains="2019").exclude(date__icontains="2018").order_by("-movie_rate")
    # result = Movie.objects.all()
    paginator = Paginator(result, 12)

    if request.method == "GET":
        page = request.GET.get('page')
        try:
            movie_li = paginator.page(page)
        except PageNotAnInteger:
            movie_li = paginator.page(1)
        except InvalidPage:
            return HttpResponse('找不到页面的内容')
        except EmptyPage:
            movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_rating_reco.html", {"movie_li": movie_li, "user_name": user_name,"year":year})





from numpy import *
import time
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
        self.n = len(self.userDict[userId])
        self.getNearestNeighbor(userId)
        self.getrecommandList(userId)
        self.getPrecision(userId)

    def getrecommandList(self, userId):
        self.recommandList = []
        recommandDict = {}
        for neighbor in self.neighbors:
            movies = self.userDict[neighbor[1]]
            for movie in movies:
                if (movie[0] in recommandDict):
                    recommandDict[movie[0]] += neighbor[0]
                else:
                    recommandDict[movie[0]] = neighbor[0]

        # 建立推荐列表
        for key in recommandDict:
            self.recommandList.append([recommandDict[key], key])
        self.recommandList.sort(reverse=True)
        self.recommandList = self.recommandList[:self.n]

    # 将ratings转换为userDict和ItemUser
    def formatRate(self):
        self.userDict = {}
        self.ItemUser = {}
        for i in self.ratings:
            # 评分最高为5 除以5 进行数据归一化
            temp = (i[1], float(i[2]) / 5)
            # 计算userDict {'1':[(1,5),(2,5)...],'2':[...]...}
            if (i[0] in self.userDict):
                self.userDict[i[0]].append(temp)
            else:
                self.userDict[i[0]] = [temp]
            # 计算ItemUser {'1',[1,2,3..],...}
            if (i[1] in self.ItemUser):
                self.ItemUser[i[1]].append(i[0])
            else:
                self.ItemUser[i[1]] = [i[0]]

    # 找到某用户的相邻用户
    def getNearestNeighbor(self, userId):
        neighbors = []
        self.neighbors = []
        # 获取userId评分的图书都有那些用户也评过分
        for i in self.userDict[userId]:
            for j in self.ItemUser[i[0]]:
                if (j != userId and j not in neighbors):
                    neighbors.append(j)
        # 计算这些用户与userId的相似度并排序
        for i in neighbors:
            dist = self.getCost(userId, i)
            self.neighbors.append([dist, i])
        # 排序默认是升序，reverse=True表示降序
        self.neighbors.sort(reverse=True)
        self.neighbors = self.neighbors[:self.k]

    # 格式化userDict数据
    def formatuserDict(self, userId, l):
        user = {}
        for i in self.userDict[userId]:
            user[i[0]] = [i[1], 0]
        for j in self.userDict[l]:
            if (j[0] not in user):
                user[j[0]] = [0, j[1]]
            else:
                user[j[0]][1] = j[1]
        return user

    # 计算余弦距离
    def getCost(self, userId, l):
        user = self.formatuserDict(userId, l)
        x = 0.0
        y = 0.0
        z = 0.0
        for k, v in user.items():
            x += float(v[0]) * float(v[0])
            y += float(v[1]) * float(v[1])
            z += float(v[0]) * float(v[1])
        if (z == 0.0):
            return 0
        return z / sqrt(x * y)

    # 推荐的准确率
    def getPrecision(self, userId):
        user = [i[0] for i in self.userDict[userId]]
        print("self.recommandList",self.recommandList)
        recommand = [i[1] for i in self.recommandList]
        print(recommand)
        count = 0.0
        if (len(user) >= len(recommand)):
            for i in recommand:
                if (i in user):
                    count += 1.0
            self.cost = count / len(recommand)
        else:
            for i in user:
                if (i in recommand):
                    count += 1.0
            self.cost = count / len(user)

    # 显示推荐列表
    def showTable(self):
        neighbors_id = [i[1] for i in self.neighbors]
        table = Texttable()
        table.set_deco(Texttable.HEADER)
        table.set_cols_dtype(["t", "t", "t", "t"])
        table.set_cols_align(["l", "l", "l", "l"])
        rows = []
        # rows.append([u"movie ID", u"Name", u"release", u"from userID"])
        for item in self.recommandList:
            fromID = []
            for i in self.movies:
                if i[0] == item[1]:
                    movie = i
                    break
            for i in self.ItemUser[item[1]]:
                if i in neighbors_id:
                    fromID.append(i)
            movie.append(fromID)
            rows.append(movie)
        print(rows)
        return rows


# 算法推荐
def home_algorithm_reco(request):
    user_name = request.get_signed_cookie("name")
    print("user_name",user_name)
    user_id = User.objects.filter(name=user_name).first().id
    print("user_id", user_id)
    movies = []
    movie_li = Movie.objects.all()
    for movie in movie_li:
        row = []
        row.append(str(movie.id))
        row.append(movie.movie_name)
        row.append(movie.movie_type)
        movies.append(row)
    print("movies", movies)
    ratings = []  # 用户id   游戏id  评分
    rating_li = MovieRating.objects.all()
    for rating in rating_li:
        row2 = []
        row2.append(rating.user_id)
        row2.append(rating.movie_id)
        row2.append(rating.rating)
        ratings.append(row2)
    print("ratings",ratings)

    demo = CF(movies, ratings, k=20)
    print("demo----",demo)
    demo.recommendByUser(str(user_id))  # 获取当前用户推荐的
    li = demo.showTable()
    print(li)
    result = []
    for i in li:
        obj = Movie.objects.filter(id=i[0]).first()
        result.append(obj)
    # result = Book.objects.all()
    print(result)
    paginator = Paginator(result[:20], 12)

    if request.method == "GET":
        # 获取 url 后面的 page 参数的值, 首页不显示 page 参数, 默认值是 1
        page = request.GET.get('page')
        try:
            movie_li = paginator.page(page)
        # todo: 注意捕获异常
        except PageNotAnInteger:
            # 如果请求的页数不是整数, 返回第一页。
            movie_li = paginator.page(1)
        except InvalidPage:
            # 如果请求的页数不存在, 重定向页面
            return HttpResponse('找不到页面的内容')
        except EmptyPage:
            # 如果请求的页数不在合法的页数范围内，返回结果的最后一页。
            movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_algorithm_reco.html", {"movie_li": movie_li, "user_name": user_name})



def home_my_browse(request):
    user_name = request.get_signed_cookie("name")
    user_obj = User.objects.filter(name=user_name).first()  # 获取当前用户
    user_id = user_obj.id
    print("user_id", user_id)
    br_li = BrowseRecords.objects.filter(user_id=user_id)
    print("br_li", br_li)
    movie_id_li = []
    for br in br_li:
        movie_id_li.append(br.movie_id)

    result = Movie.objects.filter(id__in=movie_id_li)
    paginator = Paginator(result, 12)

    if request.method == "GET":
        page = request.GET.get('page')
        try:
            movie_li = paginator.page(page)
        except PageNotAnInteger:
            movie_li = paginator.page(1)
        except InvalidPage:
            return HttpResponse('找不到页面的内容')
        except EmptyPage:
            movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_my_browse.html", {"movie_li": movie_li, "user_name": user_name})




#退出
def logout(request):
    response = redirect("/login/")
    response.set_signed_cookie("name", "123")
    return response




# 管理员登录
def login_manager(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        user_objs = UserManager.objects.filter(name=name).filter(password=password)
        if user_objs.exists():
            user_obj = user_objs.first()
            response = redirect("/home_manager/")
            response.set_signed_cookie("name_manager", name)
            request.session['islogin'] = True
            return response
    return render(request, "login_manager.html")


# 管理员注册
def reg_manager(request):
    if request.method == "POST":
        name = request.POST.get("name")
        password = request.POST.get("password")
        obj = UserManager.create(name, password)
        obj.save()
        time.sleep(0.5)
        return redirect("/login_manager/")
    return render(request, "reg_manager.html")


# 用户管理
def home_manager(request):
    user_name = request.get_signed_cookie("name_manager")
    result = User.objects.all()
    paginator = Paginator(result, 10)

    if request.method == "GET":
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


# 增加用户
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


# 删除用户
def manager_del_user(request, id):
    User.objects.filter(id=id).first().delete()
    return redirect("/home_manager/")


# 编辑用户
def manager_edit_user(request, id):
    user_name = request.get_signed_cookie("name_manager")
    obj = User.objects.filter(id=id).first()
    if request.method == "POST":
        name = request.POST.get('name')
        password = request.POST.get('password')
        age = request.POST.get('age')
        types_interest = request.POST.get('types_interest')

        obj.name = name
        obj.password = password
        obj.age = age
        obj.types_interest = types_interest

        obj.save()
        return redirect("/home_manager/")
    return render(request, "manager_edit_user.html", {"obj": obj, "user_name": user_name})



def home_manager_movie(request):
    user_name = request.get_signed_cookie("name_manager")
    result = Movie.objects.all()
    paginator = Paginator(result, 10)

    if request.method == "GET":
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


# 增加电影
def manager_add_movie(request):
    user_name = request.get_signed_cookie("name_manager")
    if request.method == "POST":
        movie_name = request.POST.get('movie_name')
        movie_rate = request.POST.get('movie_rate')
        movie_id = request.POST.get('movie_id')
        movie_img = request.POST.get('movie_img')
        brief_introduction = request.POST.get('brief_introduction')
        area = request.POST.get('area')
        date = request.POST.get('date')
        movie_type = request.POST.get('movie_type')


        obj = Movie.create(movie_name, movie_rate, movie_id, movie_img,brief_introduction,area,date,movie_type)
        obj.save()
        time.sleep(0.5)
        return redirect("/home_manager_movie/")
    return render(request, "manager_add_movie.html", {"user_name": user_name})


# 删除电影
def manager_del_movie(request, id):
    Movie.objects.filter(id=id).first().delete()
    return redirect("/home_manager_movie/")


# 编辑电影
def manager_edit_movie(request, id):
    user_name = request.get_signed_cookie("name_manager")
    obj = Movie.objects.filter(id=id).first()
    if request.method == "POST":
        movie_name = request.POST.get('movie_name')
        movie_rate = request.POST.get('movie_rate')
        movie_id = request.POST.get('movie_id')
        movie_img = request.POST.get('movie_img')
        brief_introduction = request.POST.get('brief_introduction')
        area = request.POST.get('area')
        date = request.POST.get('date')
        movie_type = request.POST.get('movie_type')

        obj.movie_name = movie_name
        obj.movie_rate = movie_rate
        obj.movie_id = movie_id
        obj.movie_img = movie_img
        obj.brief_introduction = brief_introduction
        obj.area = area
        obj.date = date
        obj.movie_type = movie_type
        obj.save()
        return redirect("/home_manager_movie/")
    return render(request, "manager_edit_movie.html", {"obj": obj, "user_name": user_name})



def home_manager_echars_type(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request,"home_manager_echars_type.html",{"user_name": user_name})

import copy
def type_data(request):
    li = Movie.objects.all()
    # rows = list(set([i.movie_type for i in li]))
    rows = []
    for i in li:
        rows.extend(i.movie_type.split("|"))
    rows2 = copy.deepcopy(rows)
    rows2 = list(set(rows2))
    dic = {}
    for row2 in rows2:
        dic[row2] = 0
    for row in rows:

        try:
            dic[row] += 1
        except:
            pass
    result = []
    for k, v in dic.items():
        dic3 = {}
        dic3["name"] = f"{k}:{v}"
        dic3["value"] = v
        result.append(dic3)
    print(result)
    return HttpResponse(json.dumps(result))



# 面积占比
def home_manager_echars_rate(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request, "home_manager_echars_rate.html",{"user_name":user_name})


def rate_data(request,movie_type):
    if movie_type == "all":
        li = Movie.objects.all()
        dic = {
            "0-1": 0,
            "1-2": 0,
            "2-3": 0,
            "3-4": 0,
            "4-5": 0,
            "5-6": 0,
            "6-7": 0,
            "7-8": 0,
            "8-9": 0,
            "9-10": 0,
        }
        for i in li:
            try:
                if float(i.movie_rate) >= 0 and float(i.movie_rate) < 1:
                    dic["0-1"] += 1
                elif float(i.movie_rate) >= 1 and float(i.movie_rate) < 2:
                    dic["1-2"] += 1
                elif float(i.movie_rate) >= 2 and float(i.movie_rate) < 3:
                    dic["2-3"] += 1
                elif float(i.movie_rate) >= 3 and float(i.movie_rate) < 4:
                    dic["3-4"] += 1
                elif float(i.movie_rate) >= 4 and float(i.movie_rate) < 5:
                    dic["4-5"] += 1
                elif float(i.movie_rate) >= 5 and float(i.movie_rate) < 6:
                    dic["5-6"] += 1
                elif float(i.movie_rate) >= 6 and float(i.movie_rate) < 7:
                    dic["6-7"] += 1
                elif float(i.movie_rate) >= 7 and float(i.movie_rate) < 8:
                    dic["7-8"] += 1
                elif float(i.movie_rate) >= 8 and float(i.movie_rate) < 9:
                    dic["8-9"] += 1
                elif float(i.movie_rate) >= 10:
                    dic["9-10"] += 1
            except:
                continue
        result = []
        for k, v in dic.items():
            dic3 = {}
            dic3["name"] = k
            dic3["value"] = v
            result.append(dic3)
        print(result)
        return HttpResponse(json.dumps(result))
    else:
        li = Movie.objects.filter(movie_type__icontains=movie_type)
        dic = {
            "0-1": 0,
            "1-2": 0,
            "2-3": 0,
            "3-4": 0,
            "4-5": 0,
            "5-6": 0,
            "6-7": 0,
            "7-8": 0,
            "8-9": 0,
            "9-10": 0,
        }
        for i in li:
            try:
                if float(i.movie_rate) >= 0 and float(i.movie_rate) < 1:
                    dic["0-1"] += 1
                elif float(i.movie_rate) >= 1 and float(i.movie_rate) < 2:
                    dic["1-2"] += 1
                elif float(i.movie_rate) >= 2 and float(i.movie_rate) < 3:
                    dic["2-3"] += 1
                elif float(i.movie_rate) >= 3 and float(i.movie_rate) < 4:
                    dic["3-4"] += 1
                elif float(i.movie_rate) >= 4 and float(i.movie_rate) < 5:
                    dic["4-5"] += 1
                elif float(i.movie_rate) >= 5 and float(i.movie_rate) < 6:
                    dic["5-6"] += 1
                elif float(i.movie_rate) >= 6 and float(i.movie_rate) < 7:
                    dic["6-7"] += 1
                elif float(i.movie_rate) >= 7 and float(i.movie_rate) < 8:
                    dic["7-8"] += 1
                elif float(i.movie_rate) >= 8 and float(i.movie_rate) < 9:
                    dic["8-9"] += 1
                elif float(i.movie_rate) >= 10:
                    dic["9-10"] += 1
            except:
                continue
        result = []
        for k, v in dic.items():
            dic3 = {}
            dic3["name"] = k
            dic3["value"] = v
            result.append(dic3)
        print(result)
        return HttpResponse(json.dumps(result))



# 评分柱状图
def home_manager_echars_rate2(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request, "home_manager_echars_rate2.html",{"user_name":user_name})


def rate_data2(request,movie_type):
    if movie_type == "all":
        dic = {
            "categories": [],
            "data": [],
        }
        dic2 = {
            "0-1": 0,
            "1-2": 0,
            "2-3": 0,
            "3-4": 0,
            "4-5": 0,
            "5-6": 0,
            "6-7": 0,
            "7-8": 0,
            "8-9": 0,
            "9-10": 0,
        }
        li = Movie.objects.all()

        print(dic2)
        for i in li:
            try:
                if float(i.movie_rate) >= 0 and float(i.movie_rate) < 1:
                    dic2["0-1"] += 1
                elif float(i.movie_rate) >= 1 and float(i.movie_rate) < 2:
                    dic2["1-2"] += 1
                elif float(i.movie_rate) >= 2 and float(i.movie_rate) < 3:
                    dic2["2-3"] += 1
                elif float(i.movie_rate) >= 3 and float(i.movie_rate) < 4:
                    dic2["3-4"] += 1
                elif float(i.movie_rate) >= 4 and float(i.movie_rate) < 5:
                    dic2["4-5"] += 1
                elif float(i.movie_rate) >= 5 and float(i.movie_rate) < 6:
                    dic2["5-6"] += 1
                elif float(i.movie_rate) >= 6 and float(i.movie_rate) < 7:
                    dic2["6-7"] += 1
                elif float(i.movie_rate) >= 7 and float(i.movie_rate) < 8:
                    dic2["7-8"] += 1
                elif float(i.movie_rate) >= 8 and float(i.movie_rate) < 9:
                    dic2["8-9"] += 1
                elif float(i.movie_rate) >= 10:
                    dic2["9-10"] += 1
            except:
                continue
        for k, v in dic2.items():
            dic["categories"].append(str(k))
            dic["data"].append(float(v))
        return HttpResponse(json.dumps(dic))
    else:
        dic = {
            "categories": [],
            "data": [],
        }
        dic2 = {
            "0-1": 0,
            "1-2": 0,
            "2-3": 0,
            "3-4": 0,
            "4-5": 0,
            "5-6": 0,
            "6-7": 0,
            "7-8": 0,
            "8-9": 0,
            "9-10": 0,
        }
        li = Movie.objects.filter(movie_type__icontains=movie_type)

        print(dic2)
        for i in li:
            try:
                if float(i.movie_rate) >= 0 and float(i.movie_rate) < 1:
                    dic2["0-1"] += 1
                elif float(i.movie_rate) >= 1 and float(i.movie_rate) < 2:
                    dic2["1-2"] += 1
                elif float(i.movie_rate) >= 2 and float(i.movie_rate) < 3:
                    dic2["2-3"] += 1
                elif float(i.movie_rate) >= 3 and float(i.movie_rate) < 4:
                    dic2["3-4"] += 1
                elif float(i.movie_rate) >= 4 and float(i.movie_rate) < 5:
                    dic2["4-5"] += 1
                elif float(i.movie_rate) >= 5 and float(i.movie_rate) < 6:
                    dic2["5-6"] += 1
                elif float(i.movie_rate) >= 6 and float(i.movie_rate) < 7:
                    dic2["6-7"] += 1
                elif float(i.movie_rate) >= 7 and float(i.movie_rate) < 8:
                    dic2["7-8"] += 1
                elif float(i.movie_rate) >= 8 and float(i.movie_rate) < 9:
                    dic2["8-9"] += 1
                elif float(i.movie_rate) >= 10:
                    dic2["9-10"] += 1
            except:
                continue
        for k, v in dic2.items():
            dic["categories"].append(str(k))
            dic["data"].append(float(v))
        return HttpResponse(json.dumps(dic))




def home_manager_echars_area(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request,"home_manager_echars_area.html",{"user_name": user_name})


def area_data(request):
    li = Movie.objects.all()
    # rows = list(set([i.area for i in li]))
    rows = []
    for i in li:
        lis = i.area.split("/")
        for ls in lis:
            rows.append(ls.strip())
    dic = {}
    for row in rows:
        dic[row] = 0
    for i in li:
        try:
            dic[i.area] += 1
        except:
            pass
    li2 = sorted(dic.items(), key=lambda x: x[1], reverse=True)
    dic2 = {}
    for i2 in li2[1:21]:
        dic2[i2[0]] = i2[1]
    result = []
    for k, v in dic2.items():
        dic3 = {}
        dic3["name"] = k
        dic3["value"] = v
        result.append(dic3)
    print(result)
    return HttpResponse(json.dumps(result))



# 上映时间折线图
def home_manager_echars_date(request):
    user_name = request.get_signed_cookie("name_manager")
    return render(request, "home_manager_echars_date.html",{"user_name":user_name})


def date_data(request):
    dic = {
        "categories": [str(i) for i in range(1940,2022)],
        "data": [],
    }
    for year in dic["categories"]:
        num = len(Movie.objects.filter(date__contains=year))
        dic["data"].append(num)

    return HttpResponse(json.dumps(dic))


def logout_manager(request):
    response = redirect("/login_manager/")
    response.set_signed_cookie("name_manager", "123")
    return response


# 电影点赞
def movie_like(request, id):
    user_name = request.get_signed_cookie("name")
    user_id = User.objects.filter(name=user_name).first().id
    
    # 检查用户是否已经点赞过
    ex = MovieLike.objects.filter(user_id=user_id).filter(movie_id=id)
    if not ex:
        # 创建点赞记录
        like_obj = MovieLike.create(user_id, id)
        like_obj.save()
        
        # 更新电影点赞数
        movie_obj = Movie.objects.filter(id=id).first()
        movie_obj.likes += 1
        movie_obj.save()
    
    return redirect(f"/home_movie_detail/{id}/")


# 电影收藏
def movie_favorite(request, id):
    user_name = request.get_signed_cookie("name")
    user_id = User.objects.filter(name=user_name).first().id
    
    # 检查用户是否已经收藏过
    ex = MovieFavorite.objects.filter(user_id=user_id).filter(movie_id=id)
    if not ex:
        # 创建收藏记录
        favorite_obj = MovieFavorite.create(user_id, id)
        favorite_obj.save()
        
        # 更新电影收藏数
        movie_obj = Movie.objects.filter(id=id).first()
        movie_obj.favorites += 1
        movie_obj.save()
    
    return redirect(f"/home_movie_detail/{id}/")


# 取消电影点赞
def movie_unlike(request, id):
    user_name = request.get_signed_cookie("name")
    user_id = User.objects.filter(name=user_name).first().id
    
    # 检查用户是否已经点赞过
    ex = MovieLike.objects.filter(user_id=user_id).filter(movie_id=id)
    if ex:
        # 删除点赞记录
        ex.delete()
        
        # 更新电影点赞数
        movie_obj = Movie.objects.filter(id=id).first()
        if movie_obj.likes > 0:
            movie_obj.likes -= 1
            movie_obj.save()
    
    return redirect(f"/home_movie_detail/{id}/")


# 取消电影收藏
def movie_unfavorite(request, id):
    user_name = request.get_signed_cookie("name")
    user_id = User.objects.filter(name=user_name).first().id
    
    # 检查用户是否已经收藏过
    ex = MovieFavorite.objects.filter(user_id=user_id).filter(movie_id=id)
    if ex:
        # 删除收藏记录
        ex.delete()
        
        # 更新电影收藏数
        movie_obj = Movie.objects.filter(id=id).first()
        if movie_obj.favorites > 0:
            movie_obj.favorites -= 1
            movie_obj.save()
    
    return redirect(f"/home_movie_detail/{id}/")


# 我的收藏
def home_my_favorites(request):
    user_name = request.get_signed_cookie("name")
    user_obj = User.objects.filter(name=user_name).first()  # 获取当前用户
    user_id = user_obj.id
    print("user_id", user_id)
    favorite_li = MovieFavorite.objects.filter(user_id=user_id)
    print("favorite_li", favorite_li)
    movie_id_li = []
    for favorite in favorite_li:
        movie_id_li.append(favorite.movie_id)

    result = Movie.objects.filter(id__in=movie_id_li)
    paginator = Paginator(result, 12)

    if request.method == "GET":
        page = request.GET.get('page')
        try:
            movie_li = paginator.page(page)
        except PageNotAnInteger:
            movie_li = paginator.page(1)
        except InvalidPage:
            return HttpResponse('找不到页面的内容')
        except EmptyPage:
            movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_my_favorites.html", {"movie_li": movie_li, "user_name": user_name})


# 我的点赞
def home_my_likes(request):
    user_name = request.get_signed_cookie("name")
    user_obj = User.objects.filter(name=user_name).first()  # 获取当前用户
    user_id = user_obj.id
    print("user_id", user_id)
    like_li = MovieLike.objects.filter(user_id=user_id)
    print("like_li", like_li)
    movie_id_li = []
    for like in like_li:
        movie_id_li.append(like.movie_id)

    result = Movie.objects.filter(id__in=movie_id_li)
    paginator = Paginator(result, 12)

    if request.method == "GET":
        page = request.GET.get('page')
        try:
            movie_li = paginator.page(page)
        except PageNotAnInteger:
            movie_li = paginator.page(1)
        except InvalidPage:
            return HttpResponse('找不到页面的内容')
        except EmptyPage:
            movie_li = paginator.page(paginator.num_pages)
    return render(request, "home_my_likes.html", {"movie_li": movie_li, "user_name": user_name})