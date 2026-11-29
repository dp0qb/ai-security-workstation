import json,sqlite3,stat
from urllib.parse import urlsplit
from pathlib import Path
root=Path('site-input/wordpress').resolve(); db=Path('db-state/site.sqlite').resolve()
assert not db.is_relative_to(root)
assert stat.S_IMODE(db.stat().st_mode)==0o600
with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
 ok=c.execute('pragma quick_check').fetchone()[0]
 read=dict(c.execute("select option_name,option_value from wp_options where option_name in ('blogname','blogdescription','siteurl')"))
 post=c.execute("select post_title,post_status,count(*) from wp_posts where post_title=? group by post_title,post_status",('Offline Fixture Record',)).fetchone()
url=urlsplit(read['siteurl'])
assert ok=='ok' and read['blogname']=='Dot Offline Fixture' and read['blogdescription']=='Offline normal workflow'
assert url.scheme=='http' and url.netloc=='wp-local.invalid' and post==('Offline Fixture Record','draft',1)
print(json.dumps({'sqlite_quick_check':ok,'readback_options':read,'draft_count':post[2],'draft_title':post[0],'draft_status':post[1],'database_outside_docroot':True,'database_mode':'0600'},sort_keys=True))
