from http.client import responses
import tkinter as tk
from tkinter import filedialog  # 添加文件对话框模块
from tkinter import scrolledtext, ttk,Event
import requests
import json

class DifyKnowledgeAssistant:
###初始化：
    def __init__(self, api_key,dataset_api_key: str,root):
    ###设定Dify访问基础
        self.api_key = api_key
        self.base_url = "http://127.0.0.1/v1"
        self.dataset_id="9adca722-c4de-4742-8c17-c8375a43e3c3"
        self.dataset_api_key=dataset_api_key

        # self.base_url = "http://127.0.0.1/chat/xEvNha0fSJ4NpHFg"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    ###设置对话界面基础参数
        self.root = root
        self.root.title("AI 对话界面")
        self.root.geometry("600x500")

        # 设置主题颜色
        self.bg_color = "#f0f0f0"
        self.user_color = "#d4edda"
        self.ai_color = "#f8d7da"
        self.text_color = "#212529"

        # 新增文档列表相关变量
        self.doc_listbox = None
        self.doc_btn_frame = None
        self.documents = None
        # self.setup_document_panel()  # 初始化文档面板

        # 创建界面组件
        self.create_main_widgets()
        self.last_ai_msg_id = None
        self.partial_ai_answer=""




    def create_main_widgets(self):
        # 主框架
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 左侧聊天区域框架（调整宽度）
        left_frame = tk.Frame(main_frame, bg=self.bg_color, width=400)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 右侧文档区域框架
        right_frame = tk.Frame(main_frame, bg=self.bg_color, width=200)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))

        self.create_left_widgets(left_frame)
        self.create_right_widgets(right_frame)

    def create_right_widgets(self,right_frame):
        # 文档列表标题
        doc_label = tk.Label(
            right_frame,
            text="知识库文档",
            bg=self.bg_color,
            font=("Arial", 12, "bold"),
            pady=5
        )
        doc_label.pack(fill=tk.X)

        # 文档列表（带滚动条）
        doc_list_frame = tk.Frame(right_frame, bg=self.bg_color)
        doc_list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(doc_list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.doc_listbox = tk.Listbox(
            doc_list_frame,
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
            font=("Arial", 10),
            bg="white",
            relief=tk.FLAT
        )
        self.doc_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.doc_listbox.yview)

        # 操作按钮区域
        self.doc_btn_frame = tk.Frame(right_frame, bg=self.bg_color)
        self.doc_btn_frame.pack(fill=tk.X, pady=(5, 0))

        refresh_btn = tk.Button(
            self.doc_btn_frame,
            text="刷新列表",
            command=self.refresh_document_list,
            bg="#17a2b8",
            fg="white",
            font=("Arial", 10),
            relief=tk.FLAT
        )
        refresh_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        delete_btn = tk.Button(
            self.doc_btn_frame,
            text="删除文档",
            command=self.delete_selected_document,
            bg="#dc3545",
            fg="white",
            font=("Arial", 10),
            relief=tk.FLAT
        )
        delete_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # 初始化加载文档列表
        self.refresh_document_list()

###设置界面框架
    def create_left_widgets(self,left_frame):

            # 聊天历史区域
        self.chat_history = scrolledtext.ScrolledText(
            left_frame,
            wrap=tk.WORD,
            width=60,
            height=20,
            font=("Arial", 12),
            bg="white",
            fg=self.text_color
        )
        self.chat_history.pack(pady=(0, 10), fill=tk.BOTH, expand=True)
        self.chat_history.config(state=tk.DISABLED)

            # 输入区域
        input_frame = tk.Frame(left_frame, bg=self.bg_color)
        input_frame.pack(fill=tk.BOTH)

        self.user_input = tk.Text(
            input_frame,
            height=3,
            font=("Arial", 12),
            wrap=tk.WORD
        )

        self.send_button = tk.Button(
            input_frame,
            text="发送",
            command=self.send_message,
            bg="#007bff",
            fg="white",
            font=("Arial", 12),
            relief=tk.FLAT
        )
        self.send_button.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(0, 15))
        self.user_input.pack(side=tk.LEFT, fill=tk.X, expand=False, padx=(0, 15))
        self.user_input.bind("<Return>", self.send_message_event)

            #         预设问题区域
        sample_frame = tk.Frame(left_frame, bg=self.bg_color)
        sample_frame.pack(fill=tk.X, pady=(5, 0))

        tk.Label(
            sample_frame,
            # text="快捷提问:",
            bg=self.bg_color,
            font=("Arial", 10)
        ).pack(side=tk.LEFT)


            # 在输入区域上方添加文件上传按钮
        file_frame = tk.Frame(left_frame, bg=self.bg_color)
        file_frame.pack(fill=tk.X, pady=(0, 10))

        self.upload_btn = tk.Button(
            file_frame,
            text="上传文件到知识库",
            command=self.upload_file_dialog,
            bg="#28a745",
            fg="white",
            font=("Arial", 10),
            relief=tk.FLAT
        )
        self.upload_btn.pack(side=tk.LEFT)

        self.file_status = tk.Label(
            file_frame,
            text="未选择文件",
            bg=self.bg_color,
            fg="#6c757d",
            font=("Arial", 10)
        )
        self.file_status.pack(side=tk.LEFT, padx=10)



###针对回车的输入
    def send_message_event(self, event):
        # 处理回车键发送，但不换行
        if not event.state & 0x0001:  # 如果没有按住Shift键
            self.send_message()
            return "break"  # 阻止默认的换行行为
        return None
###输入
    def send_message(self):
        # 获取用户输入
        user_text = self.user_input.get("1.0", tk.END).strip()
        print("消息已输入")

        if not user_text:
            return

        # 清空输入框
        self.user_input.delete("1.0", tk.END)
        # 显示用户消息
        self.display_message_user(user_text)
        print("已步出display函数")


        self.get_answer(user_text)

    def display_message_user(self,message):
        self.chat_history.config(state=tk.NORMAL)

        tag = "user_tag"
        bg_color = self.user_color
        prefix = "你: "

        # 配置标签样式
        self.chat_history.tag_config(tag,
                                     background=bg_color,
                                     relief=tk.RIDGE,
                                     borderwidth=1,
                                     lmargin1=10,
                                     lmargin2=10,
                                     rmargin=10,
                                     spacing3=5,
                                     wrap=tk.WORD)

        self.chat_history.insert(tk.END, prefix, ("bold", tag))
        self.chat_history.insert(tk.END, message + "\n\n", tag)

        self.chat_history.config(state=tk.DISABLED)
        self.chat_history.see(tk.END)  # 自动滚动到底部
        self.chat_history.update_idletasks()  # 强制更新界面

        # 配置字体样式
        self.chat_history.tag_config("bold", font=("Arial", 12, "bold"))
        print("已完成用户输入展示")

    def display_message_ai(self, message):
        self.chat_history.config(state=tk.NORMAL)


        tag = "ai_tag"
        bg_color = self.ai_color
        prefix = "AI: "

        # 配置标签样式
        self.chat_history.tag_config(tag,
                                     background=bg_color,
                                     relief=tk.RIDGE,
                                     borderwidth=1,
                                     lmargin1=10,
                                     lmargin2=10,
                                     rmargin=10,
                                     spacing3=5,
                                     wrap=tk.WORD)


        if not self.last_ai_msg_id:
            self.chat_history.insert(tk.END, prefix, ("bold", "ai_tag"))
            # self.last_ai_msg_id = self.chat_history.index(tk.END)  # 记录插入位置
            # self.partial_ai_answer = ""
        # self.partial_ai_answer += message

            # 删除旧内容并重新插入（实现更新效果）
        # self.chat_history.delete(self.last_ai_msg_id, tk.END)
        self.chat_history.insert("end",message,"ai_tag")
        self.last_ai_msg_id = self.chat_history.index(tk.END)

        #界面更新
        self.chat_history.config(state=tk.DISABLED)
        self.chat_history.see(tk.END)  # 自动滚动到底部
        self.chat_history.update_idletasks()  # 强制更新界面

        # 配置字体样式
        self.chat_history.tag_config("bold", font=("Arial", 12, "bold"))

        print("正在执行Ai输出")

###请求模型回答
    def get_answer(self, query: str, stream: bool = True) :
        """调用 Dify 知识库问答接口"""
        print("已进入“get_answer函数")
        url = f"{self.base_url}/chat-messages"
        data = {
            "inputs": {},
            "query": query,
            "response_mode": "streaming" ,
            # 自动触发知识库检索（需应用已关联知识库）
            "user":"MiangGiGi",
            "conversation_id":"",
            "auto_generate_name": False
        }

        if stream:
            # 流式响应处理
            with requests.post(url, headers=self.headers, json=data, stream=True) as response:
                # if response.status_code != 200:
                #     raise Exception(f"API 请求失败: {response.status_code} {response.text}")
                buffer = ""  # 用于处理跨行数据
                for line in response.iter_lines():
                    # print("#")
                    if line:
                        # 处理 SSE 格式（data: {...}）
                        line_str = line.decode('utf-8').strip()
                        if line_str.startswith("data:"):

                            json_str = line_str[5:].strip()  # 去掉 "data:"
                            chunk = json.loads(json_str)
                            print(chunk)
                            if "answer" in chunk:
                                self.display_message_ai(chunk["answer"])
                            # self.root.after(0, lambda: self.display_message_ai(chunk["answer"]))
                            # self.root.after(0, lambda: self.chat_history.update_idletasks())
                            self.chat_history.update_idletasks()  # 强制更新界面

                                # 提取 answer 并实时输出
                            # if "answer" in chunk:
                            #
                            #     self.root.after(0, lambda: self.display_message_ai(chunk["answer"]))
                            #     self.chat_history.update_idletasks()  # 强制更新界面


            # with requests.post(url, headers=self.headers, data=json.dumps(data), stream=True) as response:
            #     for line in response.iter_lines():
            #         if line:  # 跳过空行（如心跳包）
            #             print(line)
            #             print(line[6])
            #             # chunk = json.loads(line.decode('utf-8'))  # 解码并解析JSON
            #             # if "answer" in chunk:
            #             #     print(chunk["answer"], end="", flush=True)  # 实时打印answer



            # with requests.post(url, headers=self.headers, data=json.dumps(data), stream=True) as response:    #json=data,
            #     # print(response.text)
            #     Response=response['answer']
            #     print(Response)
            #     # for line in Response:
            #     # for line in response.iter_lines():
            #     #     if line:
            #     #         yield line.decode("utf-8")


            # return requests.post(url, headers=self.headers, data=json.dumps(data), stream=True)
            # print('print test')
            # print(response.text)


        # else:
        #     # 阻塞响应处理
        #     response = requests.post(url, headers=self.headers, json=data)
        #     result = response.json()
        #     yield result.get("answer", "No answer found.")

###文档上传窗口
    def upload_file_dialog(self):
        """打开文件选择对话框并上传文件"""
    # 支持多种常见文档类型
        filetypes = [
            ('所有支持的文件', '*.pdf *.docx *.doc *.txt *.md *.ppt *.pptx *.xls *.xlsx'),
            ('PDF 文件', '*.pdf'),
            ('Word 文档', '*.docx *.doc'),
            ('文本文件', '*.txt *.md'),
            ('Excel 文件', '*.xls *.xlsx'),
            ('PPT 文件', '*.ppt *.pptx')
        ]

    # 弹出文件选择对话框
        file_path = filedialog.askopenfilename(
            title="选择要上传的文件",
            initialdir="/",  # 默认打开用户目录
            filetypes=filetypes
        )

        if file_path:  # 如果用户选择了文件
            self.file_status.config(text=f"已选择: {file_path.split('/')[-1]}", fg="#007bff")
            self.root.update()  # 立即更新界面显示

            try:
            # 调用你的上传方法
                success = self.create_by_file(file_path)
                if success:
                    self.file_status.config(text="上传成功!", fg="#28a745")
                    self.display_message_ai(f"文件 '{file_path.split('/')[-1]}' 已成功上传到知识库")
                else:
                    self.file_status.config(text="上传失败", fg="#dc3545")
            except Exception as e:
                self.file_status.config(text=f"错误: {str(e)}", fg="#dc3545")
                self.display_message_ai(f"文件上传失败: {str(e)}")
        else:
            self.file_status.config(text="已取消选择", fg="#6c757d")

###将文档上传知识库
    def create_by_file(self, file_path: str) -> bool:
        """上传文件到 Dify 知识库"""
        # dataset-TiNDwhhbE7u4RiFqosGmqQ9W
        # http: // 127.0.0.1 / datasets / 9adca722 - c4de - 4742 - 8c17 - c8375a43e3c3 / documents
        # http://127.0.0.1/v1/datasets/{dataset_id}/document/create-by-file'
        url = f"http://127.0.0.1/v1/datasets/{self.dataset_id}/document/create-by-file"
        # url="http://127.0.0.1/datasets/9adca722-c4de-4742-8c17-c8375a43e3c3/documents/create-by-file"
        headers = {
            "Authorization": f"Bearer {self.dataset_api_key}"
        }

        data = {
            "indexing_technique": "high_quality",
            "process_rule": {
                "rules": {
                    "pre_processing_rules": [
                        {"id": "remove_extra_spaces", "enabled": True},
                        {"id": "remove_urls_emails", "enabled": False}
                    ],
                    "segmentation": {
                        "separator": "\\n\\n",  # 关键点：换行符转义
                        "max_tokens": 500
                    }
                },
                "mode": "automatic"
            }
        }


        with open(f"{file_path}", "rb") as f:
            files={
                "data": (None, json.dumps(data), "text/plain"),  # 自动处理转义
                "file": f

            }
            # files = {
            #     "data": (
            #         None,
            #         '{"indexing_technique":"high_quality",'
            #         '"process_rule":{"rules":{"pre_processing_rules":[{"id":"remove_extra_spaces","enabled":true},'
            #         '{"id":"remove_urls_emails","enabled":false}],'
            #         '"segmentation":{"separator":"\n\n","max_tokens":500}},'
            #         '"mode":"automatic"}',
            #         "text/plain"
            #     ),
            #     "file": f
            # }
            response = requests.post(url, headers=headers, files=files)
            print(response.status_code)
            print(response.json())
            if response.status_code == 200:
                return True
            else:
                error_msg = response.json().get("message", "未知错误")
                raise Exception(f"API 错误: {error_msg}")
        print("请求URL:", response.request.url)
        print("请求体:", response.request.body)
        print("请求头:", response.request.headers)
        print(file_path)

        # 作用：打印HTTP响应的状态码，用于判断请求是否成功。
        # 常见状态码示例：
        # 200：请求成功（OK）
        # 201：创建成功（Created，常见于POST请求）
        # 400：客户端错误（Bad Request，如参数错误）
        # 401：未授权（Unauthorized，API密钥无效）
        # 404：资源不存在（Not Found）
        # 500：服务器内部错误

        # 检查请求的最终URL和参数




        # try:
        #     with open(file_path, "rb") as f:
        #         files = {"file": (file_path.split("/")[-1], f)}
        #         data = {"knowledge_id": "your_knowledge_id"}  # 替换为你的知识库ID
        #         response = requests.post(url, headers=self.headers, files=files, data=data)
        #
        #     if response.status_code == 200:
        #         return True
        #     else:
        #         error_msg = response.json().get("message", "未知错误")
        #         raise Exception(f"API 错误: {error_msg}")
        # except requests.exceptions.RequestException as e:
        #     raise Exception(f"网络错误: {str(e)}")

###获取知识库的文档列表
    def refresh_document_list(self):
        """获取知识库文档列表并刷新显示"""
        url = f"http://127.0.0.1/v1/datasets/{self.dataset_id}/documents"
        headers = {"Authorization": f"Bearer {self.dataset_api_key}"}

        try:
            response = requests.get(url, headers=headers)
            print(response.status_code)
            if response.status_code == 200:
                self.documents = response.json().get("data", [])
                print("doc_listbox:", self.doc_listbox, type(self.doc_listbox))  # 检查是否为 None 或非 Listbox 类型
                self.doc_listbox.delete(0, tk.END)
                for doc in self.documents:
                    self.doc_listbox.insert(tk.END, f"{doc['name']} | {doc['id']}")
            else:
                self.display_message_ai(f"获取文档列表失败: {response.text}")
        except Exception as e:
            self.display_message_ai(f"刷新文档列表出错: {str(e)}")


    def delete_selected_document(self):
        """删除选中的文档"""
        selection = self.doc_listbox.curselection()
        if not selection:
            self.display_message_ai("请先选择要删除的文档")
            return

        selected_text = self.doc_listbox.get(selection)
        doc_id = selected_text.split("|")[-1].strip()

        doc_name = selected_text.split("|")[0].strip()
        if tk.messagebox.askyesno("确认删除", f"确定要删除文档 '{doc_name}' 吗？"):
        # 实际项目中需要通过API获取文档ID进行删除
        # 这里假设列表项存储了文档ID作为隐藏数据
        #     doc_id = self.doc_listbox.get(selection).split("|")[-1].strip()

            url = f"http://127.0.0.1/v1/datasets/{self.dataset_id}/documents/{doc_id}"
            headers = {"Authorization": f"Bearer {self.dataset_api_key}"}

            try:
                response = requests.delete(url, headers=headers)
                if response.status_code == 200:
                    self.display_message_ai(f"文档 '{doc_name}' 已删除")
                    self.refresh_document_list()
                else:
                    self.display_message_ai(f"删除失败: {response.text}")
            except Exception as e:
                self.display_message_ai(f"删除文档出错: {str(e)}")



# 使用示例
if __name__ == "__main__":
    root = tk.Tk()
    assistant = DifyKnowledgeAssistant(api_key="app-yfxapC6ghtH2MuyGF6UKmG7N",dataset_api_key="dataset-TiNDwhhbE7u4RiFqosGmqQ9W",root=root)  # 替换为你的API Key

    root.mainloop()
    # question = "暗号：\"谁是爱国者\""


