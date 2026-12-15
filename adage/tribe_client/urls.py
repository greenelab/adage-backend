from django.urls import re_path
from tribe_client import views

urlpatterns = [
    re_path(r'^$', views.connect_to_tribe, name='connect_to_tribe'),
    re_path(r'^get_settings$', views.get_settings, name='get_settings'),
    re_path(r'^logout$', views.logout_from_tribe, name='logout_from_tribe'),
    re_path(r'^get_token$', views.get_token, name='get_token'),

    re_path(
        r'^display_genesets/$',
        views.display_genesets,
        name='display_genesets'
    ),

    re_path(
        r'^display_geneset_versions/(?P<geneset>[-_\w]+)/$',
        views.display_versions,
        name='display_versions'
    ),

    re_path(r'^token$', views.return_access_token, name='return_access_token'),
    re_path(r'^return_user$', views.return_user_obj, name='return_user'),
    re_path(r'^create_geneset$', views.create_geneset, name='create_geneset'),

    re_path(
        r'^return_unpickled_genesets$',
        views.return_unpickled_genesets,
        name='return_unpickled_genesets'
    )
]
