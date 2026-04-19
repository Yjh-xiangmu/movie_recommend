from django.contrib import admin
from django.urls import path
from django.urls import path, re_path
from app01 import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # ===== 用户认证 =====
    re_path(r'^login/', views.login),
    re_path(r'^reg/', views.reg),
    re_path(r'^reg_critic/', views.reg_critic),
    re_path(r'^logout/', views.logout),
    # ✅ 需求5：用户名实时校验接口
    re_path(r'^check_username/', views.check_username),

    # ===== 电影大厅（游客可访问） =====
    re_path(r'^home/(\w+)', views.home),
    re_path(r'^home_movie_detail/(\d+)/', views.home_movie_detail),
    re_path(r'^home_reco/', views.home_reco),
    re_path(r'^home_rating_reco/(\d+)', views.home_rating_reco),
    re_path(r'^home_algorithm_reco/', views.home_algorithm_reco),
    re_path(r'^home_my_browse/', views.home_my_browse),
    re_path(r'^home_my_favorites/', views.home_my_favorites),
    re_path(r'^home_my_likes/', views.home_my_likes),

    # ===== 电影互动 =====
    re_path(r'^movie_like/(\d+)/', views.movie_like),
    re_path(r'^movie_unlike/(\d+)/', views.movie_unlike),
    re_path(r'^movie_favorite/(\d+)/', views.movie_favorite),
    re_path(r'^movie_unfavorite/(\d+)/', views.movie_unfavorite),
    # ✅ 需求8：删除自己的电影评论
    re_path(r'^delete_movie_comment/(\d+)/', views.delete_movie_comment),

    # ===== 需求3：影评人推荐电影 =====
    re_path(r'^critic_recommend_movie/(\d+)/', views.critic_recommend_movie),
    re_path(r'^critic_recommend_list/', views.critic_recommend_list),

    # ===== 管理员 =====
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
    re_path(r'^logout_manager/', views.logout_manager),

    # 数据可视化
    re_path(r'^home_manager_echars_type/', views.home_manager_echars_type),
    re_path(r'^type_data/', views.type_data),
    re_path(r'^home_manager_echars_rate2/', views.home_manager_echars_rate2),
    re_path(r'^rate_data2/(.*?)/', views.rate_data2),
    re_path(r'^home_manager_echars_rate/', views.home_manager_echars_rate),
    re_path(r'^rate_data/(.*?)/', views.rate_data),
    re_path(r'^home_manager_echars_area/', views.home_manager_echars_area),
    re_path(r'^area_data/', views.area_data),
    re_path(r'^home_manager_echars_date/', views.home_manager_echars_date),
    re_path(r'^date_data/', views.date_data),

    # 评影人审核
    re_path(r'^home_manager_critic_audit/', views.home_manager_critic_audit),
    re_path(r'^manager_approve_critic/(\d+)/', views.manager_approve_critic),
    re_path(r'^manager_reject_critic/(\d+)/', views.manager_reject_critic),

    # 账号状态管理
    re_path(r'^manager_ban_user/(\d+)/', views.manager_ban_user),
    re_path(r'^manager_unban_user/(\d+)/', views.manager_unban_user),

    # 系统管理
    re_path(r'^home_manager_sys/', views.home_manager_sys),
    re_path(r'^manager_add_announcement/', views.manager_add_announcement),
    re_path(r'^manager_edit_announcement/(\d+)/', views.manager_edit_announcement),
    re_path(r'^manager_del_announcement/(\d+)/', views.manager_del_announcement),
    re_path(r'^manager_add_carousel/', views.manager_add_carousel),
    re_path(r'^manager_edit_carousel/(\d+)/', views.manager_edit_carousel),
    re_path(r'^manager_del_carousel/(\d+)/', views.manager_del_carousel),

    # ✅ 需求2：举报管理（后台）
    re_path(r'^home_manager_reports/', views.home_manager_reports),
    re_path(r'^manager_ignore_report/(\d+)/', views.manager_ignore_report),
    re_path(r'^manager_delete_reported_post/(\d+)/', views.manager_delete_reported_post),

    # ===== 论坛 =====
    re_path(r'^forum_index/', views.forum_index),
    re_path(r'^forum_post_detail/(\d+)/', views.forum_post_detail),
    re_path(r'^forum_like_post/(\d+)/', views.forum_like_post),
    re_path(r'^home_my_posts/', views.home_my_posts),
    re_path(r'^delete_my_post/(\d+)/', views.delete_my_post),
    # ✅ 需求2：举报帖子
    re_path(r'^forum_report_post/(\d+)/', views.forum_report_post),
    # ✅ 需求8：删除论坛评论
    re_path(r'^delete_forum_comment/(\d+)/', views.delete_forum_comment),

    # ===== 需求4：关注/好友系统 =====
    re_path(r'^user_profile/(\d+)/', views.user_profile),
    re_path(r'^follow_user/(\d+)/', views.follow_user),
    re_path(r'^send_friend_request/(\d+)/', views.send_friend_request),
    re_path(r'^my_friend_requests/', views.my_friend_requests),
    re_path(r'^handle_friend_request/(\d+)/(accept|reject)/', views.handle_friend_request),
]