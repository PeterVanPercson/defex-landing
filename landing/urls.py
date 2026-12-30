from django.templatetags.static import static
from django.urls import path
from django.views.generic import RedirectView

from .discovery import company_json, llms_txt, robots, sitemap, team, why_us
from .feeds import BlogFeed
from .indexing import indexnow_key
from .pages import cookies, press_gone, privacy, security, security_txt, terms
from .views import apply, blog, blog_post, book, careers, company_moved, contact, home, ping, prototype, where_it_started

urlpatterns = [
    path('', home, name='home'),
    path('prototype/', prototype, name='prototype'),
    path('company/', company_moved),
    path('company.json', company_json, name='company_json'),
    path('why-us/', why_us, name='why_us'),
    path('team/', team, name='team'),
    path('indexnow-key.txt', indexnow_key, name='indexnow_key'),
    path('where-it-started/', where_it_started, name='where_it_started'),
    path('book/', book, name='book'),
    path('careers/', careers, name='careers'),
    path('blog/', blog, name='blog'),
    path('blog/feed.xml', BlogFeed(), name='blog_feed'),
    path('blog/<slug:slug>/', blog_post, name='blog_post'),
    path('careers/apply/', apply, name='apply'),
    path('careers/<slug:slug>/', careers, name='career_detail'),
    path('contact/', contact, name='contact'),
    path('ping/', ping, name='ping'),
    path('press/', press_gone),
    path('privacy/', privacy, name='privacy'),
    path('terms/', terms, name='terms'),
    path('security/', security, name='security'),
    path('cookies/', cookies, name='cookies'),
    path('.well-known/security.txt', security_txt, name='security_txt'),
    path('llms.txt', llms_txt, name='llms_txt'),
    path('robots.txt', robots, name='robots'),
    # browsers and crawlers ask for /favicon.ico whatever the page links
    path('favicon.ico', RedirectView.as_view(url=static('img/favicon-32.png'), permanent=True)),
    path('sitemap.xml', sitemap, name='sitemap'),
]
