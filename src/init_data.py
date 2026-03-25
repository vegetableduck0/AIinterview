import yaml
import json
from database import db

def init_positions():
    """初始化岗位数据"""
    with open('config/positions.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    for position_id, position_data in config['positions'].items():
        position_record = {
            'id': position_id,
            'name': position_data['name'],
            'description': position_data['description'],
            'tech_stack': position_data['tech_stack'],
            'ability_dimensions': position_data['ability_dimensions']
        }
        db.add_position(position_record)
        print(f"已添加岗位: {position_data['name']}")

def init_java_backend_questions():
    """初始化Java后端题库"""
    questions = [
        # 技术知识 - 初级
        {
            'position_id': 'java_backend',
            'question_type': 'tech_knowledge',
            'difficulty': 1,
            'content': '请解释Java中的HashMap工作原理，以及它与Hashtable的区别。',
            'keywords': ['HashMap', 'Hashtable', '哈希表', '线程安全', 'null'],
            'scoring_points': ['哈希表结构', '扩容机制', '线程安全性', 'null处理'],
            'common_mistakes': ['只说底层是数组', '混淆线程安全性', '不了解扩容因子'],
            'follow_up_clues': ['HashMap的扩容时机？', 'ConcurrentHashMap如何优化？'],
            'rubric': {
                'excellent': '完整解释哈希表结构、put流程、扩容机制，准确对比线程安全性',
                'good': '解释基本工作原理，能说出主要区别',
                'poor': '概念模糊，无法准确区分两者'
            },
            'reference_answer': 'HashMap基于数组+链表/红黑树实现。put时计算hash值定位桶位置，冲突时用链表存储，链表长度超过8转为红黑树。默认负载因子0.75，容量超过阈值时扩容为2倍。与Hashtable主要区别：1)HashMap非线程安全，Hashtable线程安全；2)HashMap允许null键值，Hashtable不允许；3)HashMap性能更好。'
        },
        {
            'position_id': 'java_backend',
            'question_type': 'tech_knowledge',
            'difficulty': 1,
            'content': '什么是Java的垃圾回收机制？简述G1垃圾收集器的特点。',
            'keywords': ['GC', '垃圾回收', 'G1', '分代收集', '停顿时间'],
            'scoring_points': ['GC基本概念', '分代收集', 'G1特点', 'Region划分'],
            'common_mistakes': ['混淆各种收集器', '不了解G1的Region概念', '说不清楚停顿时间目标'],
            'follow_up_clues': ['G1和CMS的区别？', '什么场景适合用G1？'],
            'rubric': {
                'excellent': '清晰解释GC原理，准确描述G1的Region划分、可预测停顿、Mixed GC等特性',
                'good': '理解GC基本概念，能说出G1主要特点',
                'poor': '概念不清，无法区分不同收集器'
            },
            'reference_answer': 'Java垃圾回收自动管理内存，回收不再使用的对象。G1收集器特点：1)将堆划分为多个Region；2)可预测停顿时间，设置目标停顿时间；3)优先回收垃圾最多的Region；4)适合大堆内存；5)并发标记和清理。'
        },
        # 技术知识 - 中级
        {
            'position_id': 'java_backend',
            'question_type': 'tech_knowledge',
            'difficulty': 2,
            'content': '请详细说明Spring Boot的自动配置原理，以及@Conditional注解的作用。',
            'keywords': ['Spring Boot', '自动配置', '@Conditional', 'starter', 'SPI'],
            'scoring_points': ['自动配置机制', 'spring.factories', '条件注解', '配置类加载'],
            'common_mistakes': ['只说简化配置', '不了解底层加载机制', '说不清楚条件判断逻辑'],
            'follow_up_clues': ['如何自定义starter？', '@ConditionalOnMissingBean的作用？'],
            'rubric': {
                'excellent': '完整解释自动配置加载流程，清晰说明条件注解的判断机制和实际应用场景',
                'good': '理解自动配置基本概念，能说明主要条件注解',
                'poor': '概念模糊，无法解释原理'
            },
            'reference_answer': 'Spring Boot自动配置通过@EnableAutoConfiguration触发，从META-INF/spring.factories加载配置类。@Conditional系列注解根据条件决定是否加载配置：@ConditionalOnClass检查类存在、@ConditionalOnProperty检查配置属性、@ConditionalOnMissingBean检查Bean缺失等。实现原理是通过Condition接口的matches方法进行条件判断。'
        },
        {
            'position_id': 'java_backend',
            'question_type': 'tech_knowledge',
            'difficulty': 2,
            'content': '解释MySQL的索引原理，B+树索引和Hash索引的区别及适用场景。',
            'keywords': ['索引', 'B+树', 'Hash', 'InnoDB', '最左前缀'],
            'scoring_points': ['B+树结构', '索引类型', '适用场景', '最左前缀原则'],
            'common_mistakes': ['混淆B树和B+树', '不了解聚簇索引', '说不清楚Hash索引限制'],
            'follow_up_clues': ['什么情况下索引会失效？', '覆盖索引是什么？'],
            'rubric': {
                'excellent': '详细解释B+树结构特点，准确对比两种索引，能说明最左前缀和覆盖索引',
                'good': '理解索引基本原理，能说出主要区别',
                'poor': '概念不清，无法解释索引原理'
            },
            'reference_answer': 'MySQL InnoDB使用B+树索引：1)非叶子节点只存键值，叶子节点存数据；2)叶子节点通过指针相连，支持范围查询；3)聚簇索引叶子节点存整行数据。Hash索引：1)精确匹配效率高；2)不支持范围查询；3)不支持排序。B+树适合范围查询和排序，Hash适合等值查询。'
        },
        # 技术知识 - 高级
        {
            'position_id': 'java_backend',
            'question_type': 'tech_knowledge',
            'difficulty': 3,
            'content': '设计一个高并发秒杀系统，需要考虑哪些关键点？如何解决超卖和性能问题？',
            'keywords': ['秒杀', '高并发', '超卖', 'Redis', '消息队列', '限流'],
            'scoring_points': ['系统架构', '库存扣减', '限流削峰', '异步处理', '数据库优化'],
            'common_mistakes': ['只说用Redis', '不考虑一致性', '忽视前端限流'],
            'follow_up_clues': ['如何保证Redis和DB一致性？', '如果Redis挂了怎么办？'],
            'rubric': {
                'excellent': '全面考虑前后端优化，详细说明库存扣减方案，能处理各种异常场景',
                'good': '说出主要优化点，基本解决超卖问题',
                'poor': '思路混乱，无法解决核心问题'
            },
            'reference_answer': '秒杀系统设计：1)前端：验证码、按钮置灰、CDN静态化；2)Nginx限流和负载均衡；3)Redis预减库存，Lua脚本保证原子性；4)消息队列异步下单，削峰填谷；5)数据库乐观锁防止超卖。解决超卖：Redis原子扣减+DB乐观锁双重保障。性能优化：缓存预热、异步处理、读写分离。'
        },
        # 项目深挖
        {
            'position_id': 'java_backend',
            'question_type': 'project_deep_dive',
            'difficulty': 2,
            'content': '请介绍你做过最复杂的一个项目，你在其中承担了什么角色？遇到了什么技术挑战？',
            'keywords': ['项目经验', '技术挑战', '架构设计', '问题解决'],
            'scoring_points': ['项目背景', '个人职责', '技术难点', '解决方案', '成果收益'],
            'common_mistakes': ['只说业务功能', '没有技术深度', '无法量化成果'],
            'follow_up_clues': ['具体怎么优化的？性能提升了多少？', '如果重新做，会有什么改进？'],
            'rubric': {
                'excellent': '清晰描述项目背景和技术架构，深入说明挑战和解决方案，能量化成果',
                'good': '基本说清楚项目情况，有一定技术细节',
                'poor': '描述模糊，缺乏技术深度'
            },
            'reference_answer': '示例回答结构：1)项目背景：XX电商平台订单系统；2)个人职责：负责订单核心模块设计和开发；3)技术挑战：高峰期QPS达10万，数据库压力大；4)解决方案：引入Redis缓存、消息队列异步处理、分库分表；5)成果：系统性能提升5倍，支撑日均百万订单。'
        },
        # 场景题
        {
            'position_id': 'java_backend',
            'question_type': 'scenario',
            'difficulty': 2,
            'content': '假设系统出现内存溢出，你会如何排查和解决？',
            'keywords': ['OOM', '内存溢出', '排查', 'JVM', 'dump'],
            'scoring_points': ['排查步骤', '工具使用', '常见原因', '解决方案'],
            'common_mistakes': ['只说重启', '不会用工具分析', '不了解JVM参数'],
            'follow_up_clues': ['如何设置JVM参数获取dump？', 'MAT分析时关注哪些指标？'],
            'rubric': {
                'excellent': '系统性地说明排查流程，熟练使用工具，能定位各种OOM原因',
                'good': '说出基本排查思路，了解常用工具',
                'poor': '无从下手，不了解排查方法'
            },
            'reference_answer': '排查步骤：1)查看日志确定OOM类型；2)配置-XX:+HeapDumpOnOutOfMemoryError获取dump；3)用MAT或VisualVM分析；4)查看大对象和GC情况。常见原因：1)内存泄漏；2)堆设置过小；3)大对象分配；4)线程过多。解决方案：修复泄漏、调整堆大小、优化代码、增加机器。'
        },
        # 行为题
        {
            'position_id': 'java_backend',
            'question_type': 'behavior',
            'difficulty': 1,
            'content': '描述一次你和团队成员产生技术分歧的经历，你是如何处理的？',
            'keywords': ['团队协作', '技术分歧', '沟通', '决策'],
            'scoring_points': ['情境描述', '分歧焦点', '处理方式', '最终结果'],
            'common_mistakes': ['只说听从领导', '回避冲突', '没有反思'],
            'follow_up_clues': ['如果最终证明你是对的，会怎么做？', '如何平衡技术理想和业务需求？'],
            'rubric': {
                'excellent': '真实案例，展现良好沟通能力和技术判断力，有反思总结',
                'good': '能说清楚情况，处理方式合理',
                'poor': '回避问题或处理不当'
            },
            'reference_answer': '示例：在XX项目中，我和同事对技术选型有分歧，他倾向用A框架，我认为B框架更适合。处理方式：1)分别列出两种方案的优缺点；2)做POC验证关键性能指标；3)邀请其他同事一起评审；4)根据验证结果选择最优方案。最终选择B框架，项目顺利完成。'
        }
    ]
    
    for q in questions:
        db.add_question(q)
    print(f"已添加Java后端题库: {len(questions)}题")

def init_web_frontend_questions():
    """初始化Web前端题库"""
    questions = [
        # 技术知识 - 初级
        {
            'position_id': 'web_frontend',
            'question_type': 'tech_knowledge',
            'difficulty': 1,
            'content': '请解释JavaScript中的原型链和继承机制。',
            'keywords': ['原型链', 'prototype', '继承', '__proto__', 'constructor'],
            'scoring_points': ['原型对象', '原型链查找', '继承方式', 'class语法'],
            'common_mistakes': ['混淆prototype和__proto__', '说不清楚查找过程', '不了解ES6 class本质'],
            'follow_up_clues': ['如何实现多重继承？', 'class和构造函数的区别？'],
            'rubric': {
                'excellent': '清晰解释原型链结构，准确描述属性查找过程，能说明各种继承方式',
                'good': '理解基本概念，能说出主要继承方式',
                'poor': '概念模糊，无法解释原型链'
            },
            'reference_answer': '每个对象都有__proto__属性指向原型对象，原型对象也有__proto__，形成原型链。属性查找时沿原型链向上搜索。继承方式：1)原型链继承；2)构造函数继承；3)组合继承；4)寄生组合继承；5)ES6 class extends。class本质还是原型继承的语法糖。'
        },
        {
            'position_id': 'web_frontend',
            'question_type': 'tech_knowledge',
            'difficulty': 1,
            'content': '什么是事件委托（事件代理）？它有什么优点？',
            'keywords': ['事件委托', '事件代理', '冒泡', '性能优化', '动态元素'],
            'scoring_points': ['事件冒泡', '委托原理', '优点', '实际应用'],
            'common_mistakes': ['说不清楚原理', '不知道利用冒泡', '说不出性能优势'],
            'follow_up_clues': ['事件委托有什么局限性？', '如何获取当前点击的元素？'],
            'rubric': {
                'excellent': '准确解释事件冒泡和委托原理，清楚说明优缺点和适用场景',
                'good': '理解基本概念，能说出主要优点',
                'poor': '概念不清，无法解释原理'
            },
            'reference_answer': '事件委托利用事件冒泡机制，将事件监听器添加到父元素而非每个子元素。优点：1)减少内存消耗，只需一个监听器；2)支持动态添加的元素；3)代码更简洁。实现：父元素监听事件，通过event.target判断具体触发元素。局限性：不适用于不冒泡的事件，需要判断目标元素。'
        },
        # 技术知识 - 中级
        {
            'position_id': 'web_frontend',
            'question_type': 'tech_knowledge',
            'difficulty': 2,
            'content': '详细说明React的虚拟DOM和Diff算法原理。',
            'keywords': ['React', '虚拟DOM', 'Diff算法', 'Fiber', 'Reconciliation'],
            'scoring_points': ['虚拟DOM概念', 'Diff策略', 'Key作用', 'Fiber架构'],
            'common_mistakes': ['只说提升性能', '不了解Diff具体过程', '不清楚Fiber改进'],
            'follow_up_clues': ['为什么不能用index作为key？', 'Fiber解决了什么问题？'],
            'rubric': {
                'excellent': '深入解释虚拟DOM和Diff算法，能说明Fiber架构的改进和意义',
                'good': '理解基本概念，能描述Diff主要过程',
                'poor': '概念模糊，无法解释原理'
            },
            'reference_answer': '虚拟DOM是JS对象表示的DOM结构，减少直接操作DOM。Diff算法：1)同层比较，时间复杂度O(n)；2)不同类型直接替换；3)相同类型比较属性；4)key优化列表对比。Fiber架构：1)将渲染工作拆分成小单元；2)支持优先级调度；3)可中断和恢复；4)为并发渲染打基础。'
        },
        {
            'position_id': 'web_frontend',
            'question_type': 'tech_knowledge',
            'difficulty': 2,
            'content': '解释浏览器的渲染机制，什么是重排和重绘？如何优化？',
            'keywords': ['渲染机制', '重排', '重绘', 'Reflow', 'Repaint', '性能优化'],
            'scoring_points': ['渲染流程', '重排重绘区别', '触发条件', '优化策略'],
            'common_mistakes': ['混淆重排和重绘', '不知道渲染流程', '说不出具体优化方法'],
            'follow_up_clues': ['哪些属性会触发重排？', 'requestAnimationFrame的作用？'],
            'rubric': {
                'excellent': '详细说明渲染流程，准确区分重排重绘，能给出多种优化方案',
                'good': '理解基本概念，能说出主要优化方法',
                'poor': '概念不清，无法解释渲染机制'
            },
            'reference_answer': '浏览器渲染：1)解析HTML构建DOM树；2)解析CSS构建CSSOM；3)合并为渲染树；4)布局计算；5)绘制页面。重排(Reflow)：几何属性变化，重新布局。重绘(Repaint)：外观变化，不重新布局。优化：1)批量修改样式；2)使用transform和opacity；3)脱离文档流动画；4)虚拟滚动；5)防抖节流。'
        },
        # 技术知识 - 高级
        {
            'position_id': 'web_frontend',
            'question_type': 'tech_knowledge',
            'difficulty': 3,
            'content': '如何设计一个大型前端项目的架构？考虑工程化、性能、可维护性。',
            'keywords': ['前端架构', '工程化', '微前端', '模块化', '性能优化'],
            'scoring_points': ['技术选型', '目录结构', '构建工具', '代码规范', '性能策略'],
            'common_mistakes': ['只说用什么框架', '不考虑团队协作', '忽视长期维护'],
            'follow_up_clues': ['如何平衡技术债和业务需求？', '微前端的优缺点？'],
            'rubric': {
                'excellent': '全面考虑各方面因素，架构设计合理，有实际落地经验',
                'good': '说出主要考虑点，方案基本合理',
                'poor': '思路混乱，缺乏架构思维'
            },
            'reference_answer': '大型前端架构：1)工程化：monorepo管理、统一构建工具、自动化CI/CD；2)模块化：按业务域拆分、公共组件库、工具函数库；3)代码规范：ESLint/Prettier、代码审查、Git工作流；4)性能：路由懒加载、资源压缩、CDN、缓存策略；5)可维护：TypeScript、文档规范、单元测试；6)微前端：适合超大型项目，独立部署。'
        },
        # 项目深挖
        {
            'position_id': 'web_frontend',
            'question_type': 'project_deep_dive',
            'difficulty': 2,
            'content': '请介绍一个你优化过的前端性能项目，具体做了什么？效果如何？',
            'keywords': ['性能优化', '首屏加载', '渲染优化', '资源优化'],
            'scoring_points': ['问题分析', '优化方案', '实施过程', '效果数据'],
            'common_mistakes': ['只说用了什么技术', '没有量化数据', '不分析问题根源'],
            'follow_up_clues': ['如何监控性能指标？', '如果效果不理想怎么办？'],
            'rubric': {
                'excellent': '系统分析问题，优化方案全面，有明确的性能指标提升数据',
                'good': '能说清楚优化思路和效果',
                'poor': '描述模糊，缺乏数据支撑'
            },
            'reference_answer': '示例：电商H5首屏优化。问题：首屏3.5秒，转化率低。方案：1)资源优化：图片懒加载、WebP格式、CDN；2)代码优化：路由懒加载、组件异步加载；3)渲染优化：SSR首屏、骨架屏；4)缓存：Service Worker离线缓存。效果：首屏降至1.2秒，转化率提升15%。监控：使用Performance API和Lighthouse。'
        },
        # 场景题
        {
            'position_id': 'web_frontend',
            'question_type': 'scenario',
            'difficulty': 2,
            'content': '实现一个无限滚动列表，需要考虑哪些性能和用户体验问题？',
            'keywords': ['无限滚动', '虚拟列表', '性能优化', '用户体验'],
            'scoring_points': ['实现方案', '性能优化', '边界处理', '用户体验'],
            'common_mistakes': ['只说监听滚动事件', '不考虑内存泄漏', '忽视加载状态'],
            'follow_up_clues': ['如果数据量很大怎么办？', '如何处理快速滚动？'],
            'rubric': {
                'excellent': '考虑虚拟列表、防抖节流、加载状态、错误处理等全面方案',
                'good': '说出基本实现和主要优化点',
                'poor': '方案简单，问题考虑不全'
            },
            'reference_answer': '实现方案：1)监听scroll事件，防抖处理；2)计算可见区域，动态渲染；3)数据分页加载。性能优化：1)虚拟列表只渲染可视区；2)使用transform GPU加速；3)图片懒加载。用户体验：1)加载动画；2)占位符防跳动；3)错误重试；4)回到顶部；5)预加载下一页。大数据量必须用虚拟列表，只渲染10-20条可见项。'
        },
        # 行为题
        {
            'position_id': 'web_frontend',
            'question_type': 'behavior',
            'difficulty': 1,
            'content': '当产品经理提出一个技术上难以实现的需求时，你会怎么处理？',
            'keywords': ['需求沟通', '技术评估', '方案协商', '业务理解'],
            'scoring_points': ['倾听理解', '技术分析', '替代方案', '沟通协商'],
            'common_mistakes': ['直接说做不到', '不说原因', '不给出替代方案'],
            'follow_up_clues': ['如果产品坚持要做呢？', '如何评估技术可行性？'],
            'rubric': {
                'excellent': '展现良好沟通能力和解决问题能力，能平衡技术和业务',
                'good': '处理方式合理，有一定沟通技巧',
                'poor': '处理生硬，缺乏沟通技巧'
            },
            'reference_answer': '处理方式：1)先充分理解需求背景和目标；2)技术分析：难点在哪、成本多高、风险是什么；3)沟通：解释技术限制，说明原因；4)提供替代方案：有没有其他方式达到业务目标；5)协商：评估优先级，分阶段实现。原则：不轻易说不可能，而是说明成本和风险，共同找最优解。'
        }
    ]
    
    for q in questions:
        db.add_question(q)
    print(f"已添加Web前端题库: {len(questions)}题")

def init_knowledge_base():
    """初始化知识库"""
    # Java后端知识库
    java_knowledge = [
        {
            'position_id': 'java_backend',
            'title': 'Java集合框架详解',
            'content': 'Java集合框架包括List、Set、Map三大接口。List有序可重复，常用ArrayList和LinkedList。Set无序不可重复，常用HashSet和TreeSet。Map键值对，常用HashMap和ConcurrentHashMap。选择依据：频繁插入删除用LinkedList，频繁查询用ArrayList，需要排序用TreeSet，高并发用ConcurrentHashMap。',
            'tags': ['Java基础', '集合框架', '数据结构'],
            'category': '技术基础',
            'chunk_id': 'java-001'
        },
        {
            'position_id': 'java_backend',
            'title': 'JVM内存模型与调优',
            'content': 'JVM内存分为堆、栈、方法区、程序计数器。堆存放对象实例，分新生代和老年代。栈存放局部变量和方法调用。调优参数：-Xms/-Xmx设置堆大小，-Xmn设置新生代大小，-XX:NewRatio设置新老比例。GC选择：小堆Serial，大堆G1，低延迟ZGC。监控工具：jstat、jmap、VisualVM。',
            'tags': ['JVM', '性能调优', 'GC'],
            'category': '技术基础',
            'chunk_id': 'java-002'
        },
        {
            'position_id': 'java_backend',
            'title': 'Spring Boot最佳实践',
            'content': 'Spring Boot最佳实践：1)配置管理：使用application-profile.yml区分环境；2)数据库连接池：使用HikariCP，配置合理大小；3)日志：使用SLF4J+Logback，异步日志提升性能；4)异常处理：全局异常处理器@ControllerAdvice；5)接口规范：统一返回格式，Swagger文档；6)监控：Actuator+Micrometer。',
            'tags': ['Spring Boot', '最佳实践', '框架'],
            'category': '框架应用',
            'chunk_id': 'java-003'
        },
        {
            'position_id': 'java_backend',
            'title': 'MySQL索引优化指南',
            'content': 'MySQL索引优化：1)选择性高的列建索引；2)最左前缀原则，联合索引按查询频率排序；3)避免索引失效：不用函数、类型转换、前导模糊查询；4)覆盖索引减少回表；5)定期分析表ANALYZE TABLE；6)大表考虑分区。EXPLAIN分析执行计划，关注type、key、rows、Extra字段。',
            'tags': ['MySQL', '索引', '性能优化'],
            'category': '系统设计',
            'chunk_id': 'java-004'
        },
        {
            'position_id': 'java_backend',
            'title': 'Redis缓存设计与应用',
            'content': 'Redis应用场景：缓存、分布式锁、计数器、消息队列、排行榜。缓存设计：1)缓存穿透：布隆过滤器或空值缓存；2)缓存击穿：热点数据永不过期或互斥锁；3)缓存雪崩：随机过期时间或熔断降级。数据类型选择：String简单值、Hash对象、List队列、Set去重、ZSet排序。持久化：RDB快照、AOF日志。',
            'tags': ['Redis', '缓存', '分布式'],
            'category': '系统设计',
            'chunk_id': 'java-005'
        },
        {
            'position_id': 'java_backend',
            'title': '分布式系统设计原则',
            'content': '分布式系统核心问题：一致性、可用性、分区容错性（CAP定理）。设计原则：1)无状态设计，便于水平扩展；2)服务拆分，单一职责；3)异步解耦，消息队列；4)熔断降级，保证可用；5)限流防刷，保护系统；6)监控告警，快速响应。常用方案：微服务架构、分布式事务TCC/Saga、分布式锁Redis/ZK。',
            'tags': ['分布式', '微服务', '架构设计'],
            'category': '系统设计',
            'chunk_id': 'java-006'
        },
        {
            'position_id': 'java_backend',
            'title': '技术面试沟通技巧',
            'content': '技术面试沟通技巧：1)听懂问题，不懂就确认，不要答非所问；2)结构化回答：先概述再展开，分点说明；3)展现思考过程，不只是结果；4)诚实面对不会的问题，可以说思路；5)主动展示亮点，引导面试官；6)准备项目细节，用STAR法则描述；7)提问环节准备有深度的问题。',
            'tags': ['面试技巧', '沟通表达', '职业发展'],
            'category': '软技能',
            'chunk_id': 'java-007'
        }
    ]
    
    # Web前端知识库
    frontend_knowledge = [
        {
            'position_id': 'web_frontend',
            'title': 'JavaScript核心概念',
            'content': 'JavaScript核心：1)作用域和闭包：函数作用域、块级作用域、闭包实现私有变量；2)this指向：默认、隐式、显式、new绑定；3)原型和继承：原型链、class语法糖；4)异步：回调、Promise、async/await、事件循环；5)ES6+：解构、展开、模块化、可选链。性能注意：避免内存泄漏、节流防抖、虚拟列表。',
            'tags': ['JavaScript', 'ES6', '核心概念'],
            'category': '前端基础',
            'chunk_id': 'fe-001'
        },
        {
            'position_id': 'web_frontend',
            'title': 'React核心原理',
            'content': 'React核心：1)组件化：函数组件、类组件、Hooks；2)状态管理：useState、useReducer、Context；3)副作用：useEffect、useLayoutEffect；4)性能优化：memo、useMemo、useCallback、懒加载；5)原理：虚拟DOM、Diff算法、Fiber架构。最佳实践：组件单一职责、状态最小化、避免过度渲染。',
            'tags': ['React', 'Hooks', '框架'],
            'category': '框架应用',
            'chunk_id': 'fe-002'
        },
        {
            'position_id': 'web_frontend',
            'title': '前端性能优化实战',
            'content': '前端性能优化：1)加载优化：代码分割、懒加载、预加载、资源压缩、CDN；2)渲染优化：减少重排重绘、使用transform、虚拟列表、骨架屏；3)缓存策略：HTTP缓存、Service Worker、本地存储；4)网络优化：HTTP/2、资源合并、雪碧图；5)监控：Performance API、Lighthouse、错误监控。指标：FCP、LCP、CLS、TTI。',
            'tags': ['性能优化', '用户体验', '工程化'],
            'category': '工程能力',
            'chunk_id': 'fe-003'
        },
        {
            'position_id': 'web_frontend',
            'title': '前端工程化实践',
            'content': '前端工程化：1)代码规范：ESLint、Prettier、Husky预提交检查；2)构建工具：Webpack/Vite配置优化；3)测试：单元测试Jest、E2E测试Cypress；4)CI/CD：GitHub Actions、Jenkins自动化部署；5)版本管理：语义化版本、CHANGELOG；6)文档：Storybook组件文档、API文档。目标：提升代码质量、开发效率、协作规范。',
            'tags': ['工程化', '构建工具', '质量保证'],
            'category': '工程能力',
            'chunk_id': 'fe-004'
        },
        {
            'position_id': 'web_frontend',
            'title': '浏览器原理与兼容',
            'content': '浏览器原理：1)渲染流程：解析HTML/CSS、构建DOM/CSSOM、渲染树、布局、绘制；2)JS引擎：V8解析、编译、执行过程；3)事件循环：宏任务、微任务、渲染时机；4)存储：Cookie、LocalStorage、SessionStorage、IndexedDB。兼容性处理：1)Polyfill；2)Autoprefixer；3)特性检测；4)优雅降级。调试技巧：Chrome DevTools、断点调试、性能分析。',
            'tags': ['浏览器', '原理', '兼容性'],
            'category': '前端基础',
            'chunk_id': 'fe-005'
        },
        {
            'position_id': 'web_frontend',
            'title': '前端面试项目准备',
            'content': '项目准备要点：1)项目背景：业务场景、用户规模、技术挑战；2)个人职责：具体负责模块、技术选型决策；3)技术难点：遇到什么问题、如何分析、解决方案；4)量化成果：性能提升数据、业务指标改善；5)技术亮点：创新点、最佳实践、开源贡献；6)反思总结：如果重做如何改进、技术债务处理。用STAR法则组织语言。',
            'tags': ['面试准备', '项目经验', '职业规划'],
            'category': '软技能',
            'chunk_id': 'fe-006'
        }
    ]
    
    for k in java_knowledge + frontend_knowledge:
        db.add_knowledge(k)
    print(f"已添加知识库: Java后端{len(java_knowledge)}条, Web前端{len(frontend_knowledge)}条")

def init_all_data():
    """初始化所有数据"""
    print("开始初始化数据...")
    init_positions()
    init_java_backend_questions()
    init_web_frontend_questions()
    init_knowledge_base()
    print("数据初始化完成!")

if __name__ == '__main__':
    init_all_data()
