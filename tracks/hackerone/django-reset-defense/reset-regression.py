"""Django owned app reset integration: fixed code only, synthetic users, no mail network."""
import hashlib
import logging
import os
from pathlib import Path
import sys
import tempfile
import time
from urllib.parse import urlsplit
import django
from django.conf import settings

assert django.get_version() == '5.2.8'
class OfflineMailUnavailable:
    def __init__(self, **kwargs):
        pass
    def send_messages(self, messages):
        assert len(messages)==1
        raise OSError("Synthetic offline delivery unavailable")

def main():
    from django.core.management import call_command
    from django.contrib.auth import get_user_model
    from django.core import mail
    from django.test import Client, override_settings
    from django.urls import reverse
    started=time.monotonic()
    call_command('migrate',verbosity=0,interactive=False)
    harmless_email="owned-fixture@example.invalid"
    unknown_email="no-fixture@example.invalid"
    old_pwd="Synthetic-first-2026-test-2026"
    new_pwd="Synthetic-rotated-2026-test-2026!"
    user=get_user_model().objects.create_user('owned-fixture',harmless_email,old_pwd)
    log_messages=[]
    class CountAuthLog(logging.Handler):
        def emit(self, record):
            # Record structure only, never render traceback or raw log values.
            log_messages.append((record.levelname,bool(record.exc_info),harmless_email not in record.getMessage()))
    logger=logging.getLogger('django.contrib.auth')
    h=CountAuthLog()
    logger.addHandler(h)
    logger.propagate=False
    def open_reset():
        c=Client(enforce_csrf_checks=True)
        assert c.get(reverse('password_reset')).status_code==200
        return c
    def post_form(c,path,fields):
        return c.post(path,{**fields,'csrfmiddlewaretoken':c.cookies['csrftoken'].value},follow=False)
    def reset(c,email):
        response=post_form(c,reverse('password_reset'),{'email':email})
        return response.status_code, getattr(response,'url',None)
    try:
        happy=open_reset()
        assert happy.post(reverse('password_reset'),{'email':harmless_email}).status_code==403
        normal=reset(happy,harmless_email)
        assert normal==(302,reverse('password_reset_done'))
        assert len(mail.outbox)==1 and mail.outbox[0].to==[harmless_email]
        addr=urlsplit(mail.outbox[0].body.strip())
        assert addr.scheme=='http' and addr.netloc=='testserver'
        link=happy.get(addr.path,follow=False)
        assert link.status_code==302 and '/set-password/' in link.url
        assert happy.get(link.url).status_code==200
        changed=post_form(happy,link.url,{'new_password1':new_pwd,'new_password2':new_pwd})
        assert changed.status_code==302 and changed.url==reverse('password_reset_complete')
        user.refresh_from_db()
        assert user.check_password(new_pwd) and not user.check_password(old_pwd)
        unknown_normal=reset(open_reset(),unknown_email)
        assert unknown_normal==normal and len(mail.outbox)==1
        completion=happy.get(reverse('password_reset_complete'))
        assert completion.status_code==200 and b'Reset completed' in completion.content

        with override_settings(EMAIL_BACKEND='__main__.OfflineMailUnavailable'):
            # An infrastructure fault is exercised only on the released, fixed framework.
            known_client, unknown_client = open_reset(), open_reset()
            fault_known=reset(known_client,harmless_email)
            fault_unknown=reset(unknown_client,unknown_email)
            known_landing=known_client.get(fault_known[1])
            unknown_landing=unknown_client.get(fault_unknown[1])
            assert known_landing.status_code==unknown_landing.status_code==200
            assert known_landing.content==unknown_landing.content==b'Reset request received'

        assert fault_known==fault_unknown==normal
        assert log_messages==[('ERROR',True,True)]
        user.refresh_from_db()
        assert user.check_password(new_pwd)
        return {
          'django':django.get_version(),'python':sys.version.split()[0],'real_django_handler':True,
          'transport':'in-process Django WSGI Test Client with CSRF enforcement',
          'real_sqlite':True,'email_backend':'Django locmem plus deliberately unavailable local test double',
          'observed':{
             'csrf_missing':403,'normal_known':normal[0],'normal_unknown':unknown_normal[0],
             'outbox_message_count':len(mail.outbox),'valid_link_get':link.status_code,'reset_confirm':changed.status_code,
             'password_updated_in_sqlite':True,'delivery_failure_known':fault_known[0],
             'delivery_failure_unknown':fault_unknown[0],'same_public_redirect':True,'same_done_page_body':True,'reset_completion_page':completion.status_code,
             'auth_error_log_records':len(log_messages),'auth_log_omits_fixture_address':True},
          'elapsed_seconds':round(time.monotonic()-started,6)}
    finally:
        logger.removeHandler(h)

if __name__ == '__main__':
    import json
    from django.urls import include,path
    from django.db import connections
    with tempfile.TemporaryDirectory(prefix='fixed-django-reset-') as t:
        root=Path(t)
        tmpl=root/'templates'/'registration'
        tmpl.mkdir(parents=True)
        templates={
          'password_reset_form.html':'<form method="post">{% csrf_token %}{{ form.as_p }}</form>',
          'password_reset_email.html':"{{ protocol }}://{{ domain }}{% url 'password_reset_confirm' uidb64=uid token=token %}",
          'password_reset_subject.txt':'Synthetic password reset',
          'password_reset_done.html':'Reset request received',
          'password_reset_complete.html':'Reset completed',
          'password_reset_confirm.html':'<form method="post">{% csrf_token %}{{ form.as_p }}</form>',
        }
        for name,value in templates.items():
            (tmpl/name).write_text(value)
        settings.configure(SECRET_KEY=os.urandom(40).hex(),ROOT_URLCONF=__name__,ALLOWED_HOSTS=['testserver'],
          INSTALLED_APPS=['django.contrib.contenttypes','django.contrib.auth','django.contrib.sessions'],
          MIDDLEWARE=['django.contrib.sessions.middleware.SessionMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware'],
          DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':root/'fixture.sqlite'}},
          TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[tmpl.parent]}],
          DEFAULT_FROM_EMAIL='noreply@example.invalid',EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
          USE_TZ=True,DEFAULT_AUTO_FIELD='django.db.models.AutoField',CSRF_FAILURE_VIEW='django.views.csrf.csrf_failure')
        django.setup()
        urlpatterns=[path('accounts/',include('django.contrib.auth.urls'))]
        try:
            receipt=main()
            assert (root/'fixture.sqlite').stat().st_size>0
        finally:
            connections.close_all()
    assert not root.exists()
    receipt['temporary_data_removed']=True
    receipt['django_forms_sha256']=hashlib.sha256((Path(django.__file__).parent/'contrib/auth/forms.py').read_bytes()).hexdigest()
    print(json.dumps(receipt,indent=2))
