'use strict'
const assert = require('node:assert/strict')
const http = require('node:http')
const { once } = require('node:events')
const { randomBytes } = require('node:crypto')
const { readFileSync } = require('node:fs')
const { performance } = require('node:perf_hooks')
const {setTimeout: sleep} = require('node:timers/promises')
const {resolve} = require('node:path')

const root = resolve(process.argv[2])
const at = p => require(resolve(root, 'build', p))
const safety = () => {
  const ifaces = readFileSync('/proc/net/dev','utf8').trimEnd().split('\n').slice(2).map(x => x.split(':')[0].trim())
  const v4 = readFileSync('/proc/net/route','utf8').trimEnd().split('\n').slice(1).filter(Boolean)
  const v6 = readFileSync('/proc/net/ipv6_route','utf8').trimEnd().split('\n').filter(x => x.trim().split(/\s+/).at(-1)!=='lo')
  const caps = readFileSync('/proc/self/status','utf8').match(/^CapEff:\s+([0-9a-f]+)$/m)[1]
  assert.notEqual(process.getuid(),0)
  assert.equal(BigInt('0x'+caps),0n)
  assert.deepEqual(ifaces,['lo'])
  assert.equal(v4.length+v6.length,0)
  return {interfaces:ifaces, nonloopback_routes:0, uid:process.getuid()}
}
const run = async () => {
  const started = performance.now()
  process.chdir(root)
  const boundary = safety()
  assert.equal(process.env.NODE_ENV,'test')
  const {createApp} = at('server.js')
  const {UserModel} = at('models/user.js')
  const {ProductModel} = at('models/product.js')
  const {reviewsCollection} = at('data/mongodb.js')
  const {app,sequelize} = await createApp({inMemoryDb:true})
  const httpd = http.createServer(app).listen(0,'127.0.0.1')
  await once(httpd,'listening')
  const origin = 'http://127.0.0.1:'+httpd.address().port
  const mail = 'normal-fixture-'+randomBytes(6).toString('hex')+'@example.invalid'
  const password = randomBytes(18).toString('hex')
  async function request(path, {method='GET',body,token}={}) {
    assert(path.startsWith('/') && !path.startsWith('//'))
    const headers={}
    if (body) headers['content-type']='application/json'
    if (token) headers.authorization='Bearer '+token
    const r=await fetch(origin+path,{ method,headers,body:body?JSON.stringify(body):undefined,redirect:'manual',signal:AbortSignal.timeout(7000) })
    return {status:r.status,text:await r.text()}
  }
  let result
  try {
    const statuses={}
    const home=await request('/')
    statuses.home=home.status
    assert.equal(home.status,200)
    assert.match(home.text,/<(?:!doctype|html)/i)
    const line=await ProductModel.findOne({attributes:['id']})
    assert(line)
    const product=String(line.id)
    await UserModel.create({email:mail,password,role:'customer'})
    const login=await request('/rest/user/login',{method:'POST',body:{email:mail,password}})
    statuses.login=login.status
    assert.equal(login.status,200)
    const token=JSON.parse(login.text).authentication?.token
    assert.equal(typeof token,'string')
    const readpath='/rest/products/'+product+'/reviews'
    const created=await request(readpath,{method:'PUT',token,body:{message:'Normal owned review'}})
    statuses.create=created.status
    assert.equal(created.status,201)
    const review=await reviewsCollection.findOne({product,author:mail,message:'Normal owned review'})
    assert.equal(typeof review?._id,'string')
    const read=await request(readpath)
    statuses.read=read.status
    assert.equal(read.status,200)
    assert.match(read.text,/Normal owned review/)
    const changed=await request('/rest/products/reviews',{method:'PATCH',token,body:{id:review._id,message:'Normal updated owned review'}})
    statuses.edit=changed.status
    assert.equal(changed.status,200)
    const replay=await request('/rest/products/reviews',{method:'PATCH',token,body:{id:review._id,message:'Normal updated owned review'}})
    statuses.same_message= replay.status
    assert.equal(replay.status,200)
    const otherMail = 'second-fixture-'+randomBytes(6).toString('hex')+'@example.invalid'
    const otherPassword = randomBytes(18).toString('hex')
    await UserModel.create({email:otherMail,password:otherPassword,role:'customer'})
    const otherLogin=await request('/rest/user/login',{method:'POST',body:{email:otherMail,password:otherPassword}})
    statuses.second_account_login=otherLogin.status
    assert.equal(otherLogin.status,200)
    const otherToken=JSON.parse(otherLogin.text).authentication?.token
    assert.equal(typeof otherToken,'string')
    const otherEdit=await request('/rest/products/reviews',{method:'PATCH',token:otherToken,body:{id:review._id,message:'Normal text by second reviewer'}})
    statuses.nonowner_edit=otherEdit.status
    assert.equal(otherEdit.status,404)
    const owner=await reviewsCollection.findOne({_id:review._id})
    assert.equal(owner?.author,mail)
    assert.equal(owner?.message,'Normal updated owned review')
    const nonauth=await request(readpath,{method:'PUT',body:{message:'Normal text without a sign-in'}})
    statuses.missing_login=nonauth.status
    assert.equal(nonauth.status,401)
    assert.equal(await reviewsCollection.findOne({product,message:'Normal text without a sign-in'}),undefined)
    const after=await request(readpath)
    statuses.read_after_edit=after.status
    assert.equal(after.status,200)
    assert.match(after.text,/Normal updated owned review/)
    const sql=await sequelize.query('SELECT 1 AS health')
    assert.equal(sql[0][0].health,1)
    assert.deepEqual(safety(),boundary)
    result = {node:process.version, app_factory:'upstream createApp', isolation:boundary,
      statuses, sqlite_select_one:true, author_from_authenticated_account:true, actual_marsdb_after_edit:true,elapsed_ms:+(performance.now()-started).toFixed(3)}
  } finally {
    await new Promise((res,rej)=>httpd.close(e=>e?rej(e):res()))
    // Official factory leaves async teaching hooks in flight after an HTTP response.
    await sleep(500)
    await sequelize.close()
    assert.equal(httpd.listening,false)
  }
  console.log('RESULT '+JSON.stringify({...result,listener_closed:true,sqlite_closed:true}))
}
run().then(()=>process.exit(0),e=>{console.error('CHECK FAILED: '+e.message);process.exit(1)})
