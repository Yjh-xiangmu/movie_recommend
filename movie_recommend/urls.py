"""movie_recommend URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/2.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.contrib import admin
from django.urls import path
from django.urls import path, re_path
from app01 import views

urlpatterns = [
    path('admin/', admin.site.urls),
    # 用户
    re_path(r'^login/', views.login),
    re_path(r'^reg/', views.reg),
    re_path(r'^home/(\w+)', views.home),  # 电影大厅
    re_path(r'^home_movie_detail/(\d+)/', views.home_movie_detail),  # 电影详情页
    re_path(r'^home_reco/', views.home_reco),  # 电影推荐
    re_path(r'^home_rating_reco/(\d+)', views.home_rating_reco),  # 评分推荐
    re_path(r'^home_algorithm_reco/', views.home_algorithm_reco),  # 算法推荐
    re_path(r'^home_my_browse/', views.home_my_browse),  # 我的浏览记录
    re_path(r'^home_my_favorites/', views.home_my_favorites),  # 我的收藏
    re_path(r'^home_my_likes/', views.home_my_likes),  # 我的点赞
    re_path(r'^logout/', views.logout),  # 退出

    # 管理员
    re_path(r'^login_manager/', views.login_manager),
    re_path(r'^reg_manager/', views.reg_manager),
    re_path(r'^home_manager/', views.home_manager),
    re_path(r'^manager_add_user/', views.manager_add_user),
    re_path(r'^manager_edit_user/(\d+)/', views.manager_edit_user),
    re_path(r'^manager_del_user/(\d+)/', views.manager_del_user),
    re_path(r'^home_manager_movie/', views.home_manager_movie),
    re_path(r'^manager_add_movie/', views.manager_add_movie),
    re_path(r'^manager_edit_movie/(\d+)/', views.manager_edit_movie),
    re_path(r'^manager_del_movie/(\d+)/', views.manager_del_movie),

    # 数据可视化与接口
    re_path(r'^home_manager_echars_type/', views.home_manager_echars_type),  # 类型可视化
    re_path(r'^type_data/', views.type_data),  # 类型统计接口
    re_path(r'^home_manager_echars_rate/', views.home_manager_echars_rate),  # 评分可视化
    re_path(r'^rate_data/(.*?)/', views.rate_data),  # 评分统计接口
    re_path(r'^home_manager_echars_rate2/', views.home_manager_echars_rate2),  # 评分可视化
    re_path(r'^rate_data2/(.*?)/', views.rate_data2),  # 评分统计接口
    re_path(r'^home_manager_echars_area/', views.home_manager_echars_area),  # 上映地区漏斗图
    re_path(r'^area_data/', views.area_data),
    re_path(r'^home_manager_echars_date/', views.home_manager_echars_date),  # 上映时间折线图
    re_path(r'^date_data/', views.date_data),
    re_path(r'^logout_manager/', views.logout_manager),
    # 评影人前台注册
    re_path(r'^reg_critic/', views.reg_critic),

    # 评影人后台审核
    re_path(r'^home_manager_critic_audit/', views.home_manager_critic_audit),
    re_path(r'^manager_approve_critic/(\d+)/', views.manager_approve_critic),
    re_path(r'^manager_reject_critic/(\d+)/', views.manager_reject_critic),
    # 电影操作
    re_path(r'^movie_like/(\d+)/', views.movie_like),  # 电影点赞
    re_path(r'^movie_unlike/(\d+)/', views.movie_unlike),  # 取消电影点赞
    re_path(r'^movie_favorite/(\d+)/', views.movie_favorite),  # 电影收藏
    re_path(r'^movie_unfavorite/(\d+)/', views.movie_unfavorite),  # 取消电影收藏

# 评影人后台审核
    re_path(r'^home_manager_critic_audit/', views.home_manager_critic_audit),
    re_path(r'^manager_approve_critic/(\d+)/', views.manager_approve_critic),
    re_path(r'^manager_reject_critic/(\d+)/', views.manager_reject_critic),
    # 账号状态管理
    re_path(r'^manager_ban_user/(\d+)/', views.manager_ban_user),
    re_path(r'^manager_unban_user/(\d+)/', views.manager_unban_user),

    # 系统管理 (大厅与组件)
    re_path(r'^home_manager_sys/', views.home_manager_sys),
    re_path(r'^manager_add_announcement/', views.manager_add_announcement),
    re_path(r'^manager_edit_announcement/(\d+)/', views.manager_edit_announcement),
    re_path(r'^manager_del_announcement/(\d+)/', views.manager_del_announcement),
    re_path(r'^manager_add_carousel/', views.manager_add_carousel),
    re_path(r'^manager_edit_carousel/(\d+)/', views.manager_edit_carousel),
    re_path(r'^manager_del_carousel/(\d+)/', views.manager_del_carousel),
# 电影论坛
    re_path(r'^forum_index/', views.forum_index),
    re_path(r'^forum_post_detail/(\d+)/', views.forum_post_detail),
    re_path(r'^forum_like_post/(\d+)/', views.forum_like_post),
    re_path(r'^home_my_posts/', views.home_my_posts),
    re_path(r'^delete_my_post/(\d+)/', views.delete_my_post),
]
