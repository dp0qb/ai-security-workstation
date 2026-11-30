import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from django.conf import settings
import django

with TemporaryDirectory(prefix="owned-list-review-") as temp:
    settings.configure(SECRET_KEY="ordinary-unit-test-key",
        ALLOWED_HOSTS=["testserver"],
        INSTALLED_APPS=["django.contrib.auth","django.contrib.contenttypes","rest_framework"],
        DATABASES={"default":{"ENGINE":"django.db.backends.sqlite3","NAME":str(Path(temp)/"fixtures.sqlite")}},
        REST_FRAMEWORK={"DEFAULT_AUTHENTICATION_CLASSES":[]},
        USE_TZ=True)
    django.setup()
    from django.db import models, connection
    from rest_framework import generics, permissions, serializers
    from rest_framework.test import APIRequestFactory, force_authenticate
    from importlib.metadata import version

    class Record(models.Model):
        owner_key=models.PositiveIntegerField()
        title=models.CharField(max_length=40)
        finalized=models.BooleanField()
        class Meta:
            app_label="local_owned"

    with connection.schema_editor() as editor:
        editor.create_model(Record)
    viewable=Record.objects.create(owner_key=10,title="Ready",finalized=True)
    draft=Record.objects.create(owner_key=10,title="In progress",finalized=False)
    other=Record.objects.create(owner_key=20,title="Another workspace",finalized=True)

    class SafeSummary(serializers.ModelSerializer):
        class Meta:
            model=Record
            fields=("id","title")

    seen=[]
    class FinalizedDetail(permissions.BasePermission):
        def has_object_permission(self,request,view,obj):
            seen.append(obj.pk)
            return obj.finalized

    class Owned:
        serializer_class=SafeSummary
        def get_queryset(self):
            return Record.objects.filter(owner_key=self.request.user.pk).order_by("id")

    class Overview(Owned,generics.ListAPIView):
        permission_classes=[permissions.IsAuthenticated,FinalizedDetail]

    class Details(Owned,generics.RetrieveAPIView):
        permission_classes=[permissions.IsAuthenticated,FinalizedDetail]

    def request(view,who,**kwargs):
        seen.clear()
        r=APIRequestFactory().get("/local-review/")
        force_authenticate(r,user=SimpleNamespace(pk=who,is_authenticated=True))
        out=view.as_view()(r,**kwargs)
        if out.status_code==200:
            out.render()
            return {"status":out.status_code,"body":json.loads(out.content),"policy_calls":list(seen)}
        return {"status":out.status_code,"policy_calls":list(seen)}

    items={
        "owner_overview":request(Overview,10),
        "other_overview":request(Overview,20),
        "owner_final":request(Details,10,pk=viewable.pk),
        "owner_draft":request(Details,10,pk=draft.pk),
        "outside_scope":request(Details,10,pk=other.pk),
    }
    # Product contract deliberately allows harmless draft titles in an owner's overview,
    # while the detail view is for finalized records only.
    assert items["owner_overview"]=={"status":200,"body":[{"id":viewable.pk,"title":"Ready"},{"id":draft.pk,"title":"In progress"}],"policy_calls":[]}
    assert items["other_overview"]=={"status":200,"body":[{"id":other.pk,"title":"Another workspace"}],"policy_calls":[]}
    assert items["owner_final"]=={"status":200,"body":{"id":viewable.pk,"title":"Ready"},"policy_calls":[viewable.pk]}
    assert items["owner_draft"]=={"status":403,"policy_calls":[draft.pk]}
    assert items["outside_scope"]=={"status":404,"policy_calls":[]}
    final_rows=Record.objects.count()
    assert final_rows==3
    connection.close()
assert not Path(temp).exists()
print(json.dumps({"django":django.get_version(),"drf":version("djangorestframework"),
    "cases":items,"database_rows":final_rows,"cleanup":True,"auth_fixture":"explicit forced test identity, not credentials"},indent=2))
