### 示例值
~~~json
{
    "index": 0,
    "children": [
      {
        "block_type": 2,
        "text": {
          "elements": [
            {
              "text_run": {
                "content": "多人实时协同，插入一切元素。不仅是在线文档，更是",
                "text_element_style": {
                  "background_color": 14,
                  "text_color": 5
                }
              }
            },
            {
              "text_run": {
                "content": "强大的创作和互动工具",
                "text_element_style": {
                  "background_color": 14,
                  "bold": true,
                  "text_color": 5
                }
              }
            }
          ],
          "style": {}
        }
      }
    ]
  }
~~~

### 相关参数
~~~txt
文档 ID：NnMnw6UwiiWa3BkMZnlcGIiUnje # 软工-通知文档ID
"2026年3月"块ID：RuIzdNIY5oQZo2xK6sXcuMvTnTd

~~~

### 标题
~~~json
{
    "index": 0,
    "children": [
        {
            "block_type": 5,
            "heading3": {
                "elements": [
                    {
                        "text_run": {
                            "content": "【】_________________________________",
                            "text_element_style": {
                                "bold": false,
                                "inline_code": false,
                                "italic": false,
                                "strikethrough": false,
                                "underline": false
                            }
                        }
                    }
                ],
                "style": {
                    "align":1,
                    "folded": false
                }
            }
        }
    ]
}

~~~
> style 中 align说明，对其方式，1-左对齐，2-居中对齐，3-右对齐

doxcnLa6KmyVQpJIRsRqm0GzSxh

### 任务（不支持）
~~~json
{
    "index": 0,
    "children": [
      {
        "block_type": 35,
        "task": {
            "folded": false,
            "content":"测试任务",
        }
      }
    ]
}
~~~


### 代办

~~~ json
{
    "index": 0,
    "children": [
      {
        "block_type": 17,
        "todo": {
            "elements":[
                {
                    "text_run":{
                        "content":"测试任务"
                    }
                }
            ]
        }
      }
    ]
}
~~~

### 图片
> https://open.feishu.cn/document/docs/docs/faq#1908ddf0
#### 1. 先创建一个空白的图片块

~~~json
{
	"index": 0,
	"children": [
		{
			"block_type": 27,
			"image": {
			}
		}
	]
}
~~~

>doxcnkXf7h9O9hJSbCXpiWqmYQh

#### 2. 上传图片素材
> https://open.feishu.cn/document/server-docs/docs/drive-v1/media/upload_all?appId=cli_a9496bf5a8389bc6

PX2rbOKvnokN8MxKNghcovkwnJf

#### 3. 替换
~~~json
{
	"replace_image": {
		"token": "Hl0gbxNIHoDBbmxuWM4cc2YTnrg",
		"align": 1
	}
}
~~~