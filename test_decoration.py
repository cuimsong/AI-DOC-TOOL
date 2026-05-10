#!/usr/bin/env python
# -*- coding: utf-8 -*-
from ppt_generator import PPTGenerator

def test_decorations():
    print("开始测试装饰元素...")
    
    # 测试学术汇报模板
    print("\n1. 测试学术汇报模板")
    generator = PPTGenerator(template_type="学术汇报")
    generator.add_title_slide("测试标题页", "学术汇报模板")
    generator.add_content_slide("测试内容页 1", ["第一项内容", "第二项内容"])
    generator.add_content_slide("测试内容页 2", ["更多内容", "详细说明"])
    generator.save("test_academic.pptx")
    print("   已保存: test_academic.pptx")
    
    # 测试工作汇报模板
    print("\n2. 测试工作汇报模板")
    generator2 = PPTGenerator(template_type="工作汇报")
    generator2.add_title_slide("测试标题页", "工作汇报模板")
    generator2.add_content_slide("测试内容页", ["工作内容", "成果展示"])
    generator2.save("test_work.pptx")
    print("   已保存: test_work.pptx")
    
    print("\n测试完成！请查看生成的PPT文件。")

if __name__ == "__main__":
    test_decorations()
