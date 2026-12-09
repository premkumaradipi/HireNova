from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('open_signup/', views.open_signup, name='open_signup'),
    path('signup/', views.signup, name='signup'),
    path('open_signin/', views.open_signin, name='open_signin'),
    path('signin/', views.signin, name='signin'),
    path('signout/', views.signout, name='signout'),
    path(
        'streamlit-login/<str:session_key>/',
        views.streamlit_login_handoff,
        name='streamlit_login_handoff',
    ),
    #admin paths
    path('open_add_job/', views.open_add_job, name='open_add_job'),
    path('add_job/', views.add_job, name='add_job'),
    path('admin_home/', views.admin_home, name='admin_home'),
    path('show_job/',views.show_job, name="show_job"),
    path('open_update_job/<int:job_id>/', views.open_update_job, name='open_update_job'),
    path('update_job/<int:job_id>/', views.update_job, name='update_job'),
    path('delete_job/<int:job_id>/', views.delete_job, name='delete_job'),
    path('manage_job/<int:job_id>/', views.manage_job, name='manage_job'),
    #jobseeker paths
    path('jobseeker_home/',views.jobseeker_home, name="jobseeker_home"),
    path('job_detail/<int:job_id>', views.job_detail, name='job_detail'),
    path(
    'save_job/<int:job_id>/',
    views.save_job,
    name='save_job'
),

path(
    'saved_jobs/',
    views.saved_jobs,
    name='saved_jobs'
),
    path('remove_saved_job/<int:saved_id>/',views.remove_saved_job,name='remove_saved_job'),
    path('apply_job/<int:job_id>/',views.apply_job,name='apply_job'),
    path('applied_jobs/',views.applied_jobs,name='applied_jobs'),
    path('myapplications/', views.myapplications, name='myapplications'),
]
