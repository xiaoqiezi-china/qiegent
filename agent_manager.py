#此模块封装与api请求的功能
import requests
import json
import debug
import config_manager
from CLI import print_1
from config_manager import ROOTPATH
#提示词构建功能
def build_prompt(prompt:list):
    file_prompt=config_manager.get_any_json('res/prompt.json')
    #arg1传参的prompt应该为有五个成员的列表。并且第二三个成员也为列表
    #分别为 relationship system_mode language_style chat_mode 和补充
    #先判断一遍传参格式
    if len(prompt)!=5:
        debug.log_error(f'构建提示词失败。错误原因:传参长度错误。预期为5实际为{len(prompt)}')
        return None
    if not(isinstance(prompt[1],list) and isinstance(prompt[2],list)):
        debug.log_error(f'构建提示词失败。错误原因:列表index=1,2项应为列表.')
        return None
    #
    total_text=""
    #开始获取第一项的提示词文本
    now=0
    key=prompt[now]
    if key in file_prompt['relationship']:
        total_text+=file_prompt['relationship'][key]+'\n'
    #开始获取第二项的提示词文本 .传参应为每一项是否开启的逻辑值。


    now=1
    key=prompt[now]
    if not key:
        debug.log_error('构建提示词失败。错误原因:index=1的列表为空列表.')
        return None
    if not all(isinstance(x,bool) for x in key):
        debug.log_error('构建提示词失败。错误原因:index=1的列表应为布尔值列表')
        return None
    sys_list=file_prompt['system_set']
    for ok,value in zip(key,sys_list.values()):
        if ok:
            total_text+=value+'\n'
    #开始获取第三项的提示词文本。与第二项的逻辑相同。
    now=2
    key=prompt[now]
    if not key:
        debug.log_error('构建提示词失败。错误原因:index=2的列表为空列表.')
        return None
    if not all(isinstance(x,bool) for x in key):
        debug.log_error('构建提示词失败。错误原因:index=2的列表应为布尔值列表')
        return None
    lg_list=file_prompt['language_style']
    for ok,value in zip(key,lg_list.values()):
        if ok:
            total_text+=value+'\n'
    #开始获取第四项的提示词文本 与第一项的逻辑相同
    now=3
    key=prompt[now]
    if key in file_prompt['chat_mode']:
        total_text+=file_prompt['chat_mode'][key]+'\n'
    #将第五项加入到total_text
    total_text+=prompt[4]+'\n'
    #完事了
    return total_text

#会话管理器
class MessageManager:

    def __init__(self,session:str):
        path=ROOTPATH / session
        if not path.exists():
            raise ValueError("会话文件不存在。使用build_session函数去创建会话文件.")
        file_text=path.read_text(encoding='utf-8')
        self._path=path
        try:
            self._json:dict=json.loads(file_text)

            if 'messages' not in self._json:
                raise ValueError(f"会话文件不符合格式.")
            self._messages:list=self._json.get('messages')
        except Exception as e:
            raise ValueError(f"会话文件格式错误.报错{e}")
    def get_messages(self):
        return self._messages

    def save(self):
        self._path.write_text(json.dumps(self._json,ensure_ascii=False),encoding='utf-8')

    def get_count(self):
        return len(self._messages)
    def set_reasoning(self,index:int,reasoning:str):
        if 'reasoning' not in self._json:
            debug.log_error('sessions文件异常！不存在reasoning存储字段。')
            return
        self._json['reasoning'][str(index)]=reasoning
    def get_reasoning(self,index:int):
        if 'reasoning' not in self._json:
            debug.log_error('sessions文件异常！不存在reasoning存储字段。')
            return
        if str(index) not in self._json['reasoning']:
            debug.log_warning('此序号不对应思考文本')
            return None
        return self._json['reasoning'][str(index)]

    def append_assistant(self,content:str):
        self._messages.append(
            {"role":'assistant','content':content}
        )
        pass
    def append_user(self,content:str):
        self._messages.append(
            {"role":'user','content':content}
        )
        pass
    def append_system(self,content:str):
        self._messages.append(
            {"role":'system','content':content}
        )
        pass
    def remove_index(self,index:int):
        if index<0 or index> len(self._messages)-1:
            debug.log_error('索引超出下标')
            return False
        del self._messages[index]
        return True
    def change_index_content(self,index:int,content:str):
        if index<0 or index> len(self._messages)-1:
            debug.log_error('索引超出下标')
            return None
        #修改并返回原始值
        if 'content' not in self._messages[index]:
            debug.log_error('此项不存在content')
            return None
        origin=self._messages[index]['content']
        self._messages[index]['content']=content
        return origin
    def get_index_content(self,index:int):
        if index<0 or index> len(self._messages)-1:
            debug.log_error('索引超出下标')
            return None
        if 'content' not in self._messages[index]:
            debug.log_error('此项不存在content')
            return None
        origin=self._messages[index]['content']
        return origin
    def get_index_role(self,index:int):
        if index<0 or index> len(self._messages)-1:
            debug.log_error('索引超出下标')
            return None
        if 'role' not in self._messages[index]:
            debug.log_error('此项不存在role')
            return None
        origin=self._messages[index]['role']
        return origin

#Agent主类
class Agent:
    def get_mm(self):
        return self._message_manager


    def __init__(self,model,api_url:str,api_key:str,message_manager:MessageManager):
        self._model=model
        self._api_url=api_url
        self._api_key=api_key

        self._message_manager=message_manager
    def send(self,content:str):
        self._message_manager.append_user(content)
        headers={
            'content-type':'application/json',
            'Authorization':'Bearer '+self._api_key
        }
        body={
            'model':self._model,
            'messages':self._message_manager.get_messages(),
            'stream':False
        }
        response=None
        try:
            response=requests.post(self._api_url,headers=headers,json=body)
        except Exception as e:
            debug.log_error(f"网络请求错误{e} {body} {headers}")
        if not response:
            return None
        try:
            dic=response.json()
            if 'choices' in dic:

                ai_reply=dic['choices'][0]['message']['content']
                self._message_manager.append_assistant(ai_reply)
                #获取前一项追加的assistant项的索引并设置他的思考文本
                self._message_manager.set_reasoning(self._message_manager.get_count()-1,dic['choices'][0]['message']['reasoning_content'])
                self._message_manager.save()
                return ai_reply
            else:
                debug.log_error(f"请求失败.具体的{response.text} ")
                return None

        except Exception as e:
            debug.log_error(f"解析返回出错{e} {response.text}")
            return None
def build_session(prompt:str,path:str):
    session={
        'reasoning':{},
        'messages':[
            {'role':'system','content':prompt}
        ]
    }
    path2=ROOTPATH / path
    try:
        path2.parent.mkdir(exist_ok=True,parents=True)
        path2.write_text(json.dumps(session,ensure_ascii=False),encoding='utf-8')
        return True
    except Exception as e:
        debug.log_error(f"构建session时报错{e}")
        return False

def connect_test_deepseek(key:str):
    header={
        'content-type':'application/json',
        'authorization':f'Bearer {key}'
    }

    try:
        response=requests.get('https://api.deepseek.com/user/balance',headers=header)
        reply=response.json()
        ok=reply.get('is_available')
        if ok:
            #API可用
            if reply['balance_infos'][0]['total_balance'] ==float(0):
                debug.log_warning("没钱啦💰 快去充点钱")

            debug.log_inform(f'鉴权通过。API可用')
            return True
        else:
            #其他
            debug.log_error('鉴权失败.')
            return False
    except Exception as e:
        debug.log_error(f"鉴权执行网络请求时出现错误 {e}")
        return False