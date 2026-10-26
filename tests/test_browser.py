"""HTTP browser regressions. All Supabase requests are intercepted; no production writes."""
import base64
import functools
import http.server
import json
import shutil
import threading
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
MOCK = """
export function createClient(url,key){
 const state=window.testCloud={url,key,otp:[],reads:0};
 let listener;
 return {
 auth:{
 onAuthStateChange(fn){listener=fn;window.cloudEvent=(event,session)=>listener(event,session)},
 async getSession(){return {data:{session:null}}},
 async signInWithOtp(args){state.otp.push(args);return {error:window.otpError?{message:'Email provider unavailable'}:null}},
 async signOut(){listener('SIGNED_OUT',null);return {error:null}}
 },
 from(table){return {select(){return {async limit(){
 state.reads++;
 if(window.failCloud)return {error:{message:'test connection failure'}};
 if(window.delayCloud)await new Promise(r=>window.releaseCloud=r);
 return {data:table==='pets'?[{id:'cloud-pet',name:'雲端毛孩',species:'cat',joined_on:'2026-01-01'}]:[]};
 }}}}}
 };
}
"""

class BrowserTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT))
  cls.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
  threading.Thread(target=cls.server.serve_forever,daemon=True).start()
  cls.pw=sync_playwright().start()
  cls.browser=cls.pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
  cls.url=f'http://localhost:{cls.server.server_port}'
 @classmethod
 def tearDownClass(cls):
  cls.browser.close();cls.pw.stop();cls.server.shutdown();cls.server.server_close()
 def setUp(self):
  self.context=self.browser.new_context(timezone_id='Asia/Taipei')
  self.context.route('https://esm.sh/**',lambda route:route.fulfill(content_type='text/javascript',body=MOCK))
  self.page=self.context.new_page();self.errors=[]
  self.page.on('pageerror',lambda e:self.errors.append(str(e)))
  self.page.goto(self.url);self.page.wait_for_function('window.testCloud')
 def tearDown(self):
  self.assertEqual(self.errors,[]);self.context.close()
 def pet(self,name):
  self.page.locator('[data-action=addPet]').click()
  self.page.locator('[name=name]').fill(name)
  self.page.locator('form[data-form=pet] button').click()
 def login(self):
  self.page.locator('#account-btn').click()
  self.page.locator('[name=email]').fill('test@example.com')
  self.page.locator('form[data-form=login] button').click()
  self.page.wait_for_function('window.testCloud.otp.length===1')
 def test_login_button_and_redirect(self):
  self.login()
  args=self.page.evaluate('window.testCloud.otp[0]')
  self.assertEqual(args['email'],'test@example.com')
  self.assertEqual(args['options']['emailRedirectTo'],self.url+'/')
 def test_login_error_keeps_form_available(self):
  self.page.evaluate('window.otpError=true');self.login()
  self.assertIn('Email provider unavailable',self.page.locator('#toast').inner_text())
  self.assertTrue(self.page.locator('form[data-form=login] button').is_enabled())
 def test_successful_cloud_read_and_logout(self):
  self.pet('離線紀錄')
  self.page.evaluate("window.cloudEvent('SIGNED_IN',{user:{id:'user-a'}})")
  self.page.wait_for_function("document.querySelector('#screen').textContent.includes('雲端毛孩')")
  self.assertNotIn('離線紀錄',self.page.locator('#screen').inner_text())
  self.page.locator('#account-btn').click();self.page.locator('[data-action=logout]').click()
  self.assertIn('離線紀錄',self.page.locator('#screen').inner_text())
 def test_cloud_failure_does_not_expose_or_erase_guest_records(self):
  self.pet('本機毛孩')
  self.page.evaluate("window.failCloud=true;window.cloudEvent('SIGNED_IN',{user:{id:'user-a'}})")
  self.page.wait_for_function("document.querySelector('#mode-banner').textContent.includes('雲端讀取失敗')")
  self.assertNotIn('本機毛孩',self.page.locator('#screen').inner_text())
  self.page.locator('[data-action=addPet]').click()
  self.page.locator('[name=name]').fill('不能寫入')
  self.page.locator('form[data-form=pet] button').click()
  self.assertIn('雲端尚未讀取成功',self.page.locator('#toast').inner_text())
  self.page.evaluate("window.cloudEvent('SIGNED_OUT',null)")
  self.assertIn('本機毛孩',self.page.locator('#screen').inner_text())
 def test_logout_discards_delayed_cloud_read(self):
  self.pet('保留本機')
  self.page.evaluate("window.delayCloud=true;window.cloudEvent('SIGNED_IN',{user:{id:'user-a'}})")
  self.page.wait_for_function('Boolean(window.releaseCloud)')
  self.page.evaluate("window.cloudEvent('SIGNED_OUT',null);window.delayCloud=false;window.releaseCloud()")
  self.page.wait_for_timeout(150)
  self.assertIn('保留本機',self.page.locator('#screen').inner_text())
  self.assertNotIn('雲端毛孩',self.page.locator('#screen').inner_text())
 def test_whitespace_and_walk_pet_isolation(self):
  self.pet('   ')
  self.assertIn('不能只有空白',self.page.locator('#toast').inner_text())
  self.page.locator('[name=name]').fill('第一隻');self.page.locator('form[data-form=pet] button').click()
  self.page.locator('[data-action=pets]').click();self.pet('第二隻')
  self.page.locator('.tabbar [data-tab=walk]').click();self.page.locator('[data-action=walkToggle]').click()
  self.page.wait_for_timeout(1100)
  self.page.locator('.tabbar [data-tab=home]').click();self.page.locator('[data-action=pets]').click()
  self.page.locator('[data-action=choosePet]').first.click()
  self.assertIn('先完成',self.page.locator('#toast').inner_text())
  self.assertIn('第二隻',self.page.locator('#screen').inner_text())
  self.page.locator('.tabbar [data-tab=walk]').click();self.page.locator('[data-action=walkSave]').click()
  self.assertIn('散步完成',self.page.locator('#screen').inner_text())
 def test_guest_photo_survives_reload(self):
  self.pet('照片毛孩');self.page.locator('.tabbar [data-tab=diary]').click()
  self.page.locator('[data-action=addDiary]').click();self.page.locator('[name=note]').fill('照片測試')
  self.page.locator('[name=photo]').set_input_files(str(ROOT/'icons/icon-192.png'))
  self.page.locator('form[data-form=diary] button').click()
  self.page.wait_for_function("document.querySelector('#toast').textContent.includes('日記已儲存')")
  self.page.reload();self.page.locator('.tabbar [data-tab=gallery]').click()
  self.page.wait_for_function("document.querySelector('.gallery img')?.naturalWidth>0")
  self.page.locator('[data-action=viewPhoto]').click()
  self.assertTrue(self.page.get_by_role('dialog',name='照片回憶').is_visible())

if __name__=='__main__':unittest.main(verbosity=2)
