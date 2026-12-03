# HTML 与 CSS

> 岗位：Web 前端开发工程师  
> 数据来源：`docs/knowledge_webfront.xlsx` 知识库 + `docs/question_webfront.xlsx` 题库  
> 本文聚合知识块：43 条

---

## HTML5 语义化标签详解

- **知识块 ID**：`WEB-HTML-001`
- **标签**：HTML5、语义化标签、header、footer、article
- **关联题目**：`WEB-BASE-001` HTML5 中新增了哪些语义化标签？请举例说明。

### 核心内容

HTML5 新增了多个语义化标签，用于更清晰地描述页面结构。`<header>` 定义页面或章节的页眉，通常包含标题、导航；`<footer>` 定义页脚，包含版权、联系方式；`<article>` 表示独立的自包含内容，如博客文章；`<section>` 表示文档中的一个区块，通常带有标题；`<nav>` 包裹主要导航链接；`<aside>` 表示侧边栏或与主内容间接相关的内容。使用语义化标签能提升 SEO（搜索引擎更易理解页面结构），增强可访问性（屏幕阅读器能识别区域），并使代码更易维护。

### 常见考点

- HTML5
- 语义化标签
- header
- footer
- article

### 优秀回答要点

**WEB-BASE-001 参考回答：**

HTML5 新增的语义化标签包括 `<header>`（页眉）、`<footer>`（页脚）、`<article>`（独立文章）、`<section>`（文档区块）、`<nav>`（导航）、`<aside>`（侧边栏）等。它们使代码结构更清晰，有利于 SEO 和可访问性，便于开发者理解和维护。

**学习建议**：实际开发中应优先使用语义化标签替代无意义的 `<div>`，并注意嵌套规则。

---

## HTML5 表单新特性

- **知识块 ID**：`WEB-HTML-002`
- **标签**：HTML5、表单、input类型、验证
- **关联题目**：`WEB-BASE-022` 请解释 CSS 选择器的优先级是如何计算的？
- **关联题目**：`WEB-PROJECT-003` 描述你在项目中实现的一个复杂表单，并说明如何做表单验证和性能优化。

### 核心内容

HTML5 为 `<input>` 增加了多种新类型：`email`、`tel`、`url`、`number`、`range`、`date`、`color` 等，浏览器会提供对应的键盘或选择控件，并内置基础验证（如 `required` 属性）。新增 `<datalist>` 提供输入建议，`<output>` 显示计算结果，`placeholder` 属性提供输入提示。这些特性可减少 JavaScript 代码量，提升用户体验，但样式定制较困难，常需配合 CSS 增强。

### 常见考点

- HTML5
- 表单
- input类型
- 验证
- CSS
- 选择器优先级
- 权重
- 性能优化
- v-model
- 受控组件

### 优秀回答要点

**WEB-BASE-022 参考回答：**

CSS 优先级权重：行内样式（1000）&gt; ID 选择器（100）&gt; 类/伪类/属性选择器（10）&gt; 标签/伪元素（1）&gt; 通配符（0）。相同权重后定义的覆盖。!important 最高，但应谨慎使用。例如 `#nav .item` 权重 100+10=110，`div.item` 权重 1+10=11，故前者优先。

**WEB-PROJECT-003 参考回答：**

在项目中实现了一个多步骤报名表单，包含用户信息、地址、上传等。使用 Vue 的 VeeValidate 配合 yup 做校验，实现字段级错误提示。性能优化：对输入验证使用防抖，减少校验触发频率；表单项过多时，使用虚拟滚动；对于动态增加的表单项，使用唯一 key 避免重新渲染。

**学习建议**：了解各类型浏览器的兼容性，对老旧浏览器需降级处理。

---

## HTML5 音视频标签

- **知识块 ID**：`WEB-HTML-003`
- **标签**：HTML5、video、audio、媒体
- **关联题目**：`WEB-PROJECT-006` 描述你在项目中遇到的一个复杂交互组件（如可拖拽、可缩放），你是如何实现的？

### 核心内容

`<video>` 和 `<audio>` 标签允许在网页中直接嵌入媒体文件，无需 Flash。支持 `src`、`controls`、`autoplay`、`loop`、`preload` 等属性。可通过 JavaScript 控制播放（play、pause、currentTime 等）。不同浏览器支持的编码格式不同，通常需准备 MP4（H.264）和 WebM 两种格式。还可通过 `<source>` 标签提供多个备用资源。

### 常见考点

- HTML5
- video
- audio
- 媒体
- 拖拽
- 交互组件
- 原生事件
- 第三方库

### 优秀回答要点

**WEB-PROJECT-006 参考回答：**

项目需要实现一个可拖拽、缩放的可视化看板。我选择使用 interact.js 库简化手势处理。难点：1. 缩放时保持子元素比例，使用 CSS transform 处理；2. 边界限制，监听 dragmove 事件限制坐标；3. 多个元素交互时避免事件冲突，通过 stopPropagation 和标识区分；4. 性能优化，使用 requestAnimationFrame 批量更新位置。

**学习建议**：掌握常用 API 和事件，注意移动端自动播放策略。

---

## Canvas 基础绘图

- **知识块 ID**：`WEB-HTML-004`
- **标签**：HTML5、canvas、绘图
- **关联题目**：`WEB-SCENE-016` 场景：实现一个类似 CodePen 的在线代码编辑器，需要实时预览 HTML/CSS/JS，你如何设计？

### 核心内容

`<canvas>` 元素通过 JavaScript 在网页上绘制图形。获取上下文（2d 或 webgl）后，可绘制矩形、路径、文本、图像等。支持变换（translate、rotate、scale）、像素操作、动画。常用于数据可视化、游戏、在线编辑器。Canvas 的绘图是立即模式的，不保留图形对象，适合频繁重绘的场景。

### 常见考点

- HTML5
- canvas
- 绘图
- 在线编辑器
- iframe
- 实时预览
- 沙箱

### 优秀回答要点

**WEB-SCENE-016 参考回答：**

采用 iframe，将用户编辑的 HTML、CSS、JS 拼接成完整文档，通过 iframe.srcdoc 或 blob URL 注入。使用 sandbox 属性限制权限（如 allow-scripts）。为减少卡顿，使用防抖延迟更新。CSS 和 JS 需考虑作用域隔离（如 CSS 加前缀，JS 使用 iframe 内 window）。

**学习建议**：练习绘制基本图形，理解坐标系和状态保存/恢复。

---

## SVG 基础与使用

- **知识块 ID**：`WEB-HTML-005`
- **标签**：HTML5、SVG、矢量图
- **关联题目**：`WEB-SCENE-017` 场景：实现一个星级评分组件，支持半星和只读/可编辑状态，你会如何设计？

### 核心内容

SVG（可缩放矢量图形）使用 XML 描述矢量图形，放大不失真。可直接嵌入 HTML，或作为 `<img>` 引用。可通过 CSS 和 JavaScript 操作。支持形状（矩形、圆形、路径）、文本、滤镜、动画。与 Canvas 相比，SVG 保留图形对象，适合交互性强的图标、图表。

### 常见考点

- HTML5
- SVG
- 矢量图
- 评分
- 组件
- 半星

### 优秀回答要点

**WEB-SCENE-017 参考回答：**

设计一个 StarRating 组件，接收 value 和 max 分数。通过计算每个星星的填充宽度（(value - index) * 100%）实现半星，使用字体图标或 SVG 作为背景。可编辑时监听点击事件，计算点击位置对应的分数，触发 change 事件。只读时禁用交互。

**学习建议**：掌握常用形状标签，了解与 Canvas 的适用场景区别。

---

## Web 存储（localStorage/sessionStorage）

- **知识块 ID**：`WEB-HTML-006`
- **标签**：HTML5、localStorage、sessionStorage、存储
- **关联题目**：`WEB-BASE-038` 请说明浏览器缓存机制，包括强缓存和协商缓存，以及相关 HTTP 头。
- **关联题目**：`WEB-PROJECT-001` 在你的前端项目中，你是如何管理全局状态（如用户信息、主题）的？
- **关联题目**：`WEB-PROJECT-014` 描述你在项目中实现的国际化（i18n）方案，包括多语言切换、动态加载语言包。

### 核心内容

Web Storage 提供了在客户端存储键值对的方式。`localStorage` 持久化保存，除非手动清除；`sessionStorage` 仅在当前会话有效，关闭页面即清除。存储大小为 5-10MB。数据以字符串形式存储，存取需用 `JSON.stringify/parse`。常用于保存用户偏好、主题、临时数据。注意不要存储敏感信息。

### 常见考点

- HTML5
- localStorage
- sessionStorage
- 存储
- 强缓存
- 协商缓存
- Cache-Control
- ETag
- 状态管理
- Vuex
- Redux
- 全局变量
- 国际化
- i18n
- vue-i18n
- 语言包

### 优秀回答要点

**WEB-BASE-038 参考回答：**

强缓存：浏览器直接使用本地缓存，状态码 200（from disk/memory cache），相关头 Cache-Control（max-age）、Expires。协商缓存：强缓存失效后，携带 Last-Modified 或 ETag 向服务器验证，服务器返回 304 则继续使用缓存。合理配置缓存策略，如对静态资源使用 hash 文件名实现永久缓存。

**WEB-PROJECT-001 参考回答：**

在项目中，我使用 Vuex（或 Pinia）管理全局状态。将状态按模块拆分（如 user、settings、cart），通过 mutations 同步修改，actions 处理异步逻辑（如登录请求）。使用插件如 vuex-persistedstate 将用户 token 和主题保存到 localStorage，实现页面刷新后状态恢复。

**WEB-PROJECT-014 参考回答：**

项目使用 vue-i18n 实现国际化。语言包按模块拆分为多个 JSON 文件（如 common、user），使用 webpack 的 require.context 动态加载。通过异步组件方式，切换语言时只加载对应模块。用户选择存储在 localStorage 中，刷新后自动加载。设置 HTML 的 lang 属性和方向（如阿拉伯语 RTL）。

**学习建议**：熟悉 API（setItem、getItem、removeItem），思考与 Cookie 的优劣。

---

## Web Worker 多线程

- **知识块 ID**：`WEB-HTML-007`
- **标签**：HTML5、Web Worker、多线程
- **关联题目**：`WEB-SCENE-007` 场景：前端需要展示大量实时数据（如股票列表），每秒更新，如何保证性能不卡顿？

### 核心内容

Web Worker 允许在后台线程运行 JavaScript，避免阻塞 UI 主线程。Worker 通过独立文件创建，通过 `postMessage` 和 `onmessage` 与主线程通信。不能操作 DOM，适合处理复杂计算、数据处理。SharedWorker 可被多个页面共享。注意 Worker 内无法使用 window 对象。

### 常见考点

- HTML5
- Web Worker
- 多线程
- 实时数据
- 虚拟列表
- requestAnimationFrame

### 优秀回答要点

**WEB-SCENE-007 参考回答：**

采用虚拟列表（如 react-virtualized），只渲染可视区行。数据变化时，使用不可变数据（Immer）比较，只更新变化行的样式。对于频繁的推送，使用 requestAnimationFrame 批量更新，避免每毫秒更新。复杂的计算（如数据处理）放在 Web Worker 中，主线程只负责渲染。

**学习建议**：理解 Worker 的使用场景，尝试将耗时的数据处理迁移到 Worker。

---

## WebSocket 实时通信

- **知识块 ID**：`WEB-HTML-008`
- **标签**：HTML5、WebSocket、实时通信
- **关联题目**：`WEB-PROJECT-011` 描述你在项目中如何实现 WebSocket 实时通信（如聊天、消息推送）。

### 核心内容

WebSocket 提供全双工通信，通过一次握手建立持久连接，服务器可主动推送数据。API 简单：`new WebSocket(url)`，监听 `onopen`、`onmessage`、`onclose`、`onerror`。发送数据用 `send()`。需要处理心跳和断线重连。常用于聊天、实时通知、协同编辑。

### 常见考点

- HTML5
- WebSocket
- 实时通信
- 心跳
- 重连

### 优秀回答要点

**WEB-PROJECT-011 参考回答：**

项目需要实现客服聊天。使用原生 WebSocket 封装一个类，包含连接、发送、监听方法。加入心跳机制（定时发送 ping），收到 pong 保持连接；检测到断开后，使用指数退避策略重连。多页面时，考虑使用 SharedWorker 或仅在一个 tab 维护连接，通过 localStorage 或 BroadcastChannel 通信。

**学习建议**：了解 WebSocket 与 HTTP 的区别，实现简单心跳机制。

---

## HTML5 拖拽 API

- **知识块 ID**：`WEB-HTML-009`
- **标签**：HTML5、拖拽、drag and drop
- **关联题目**：`WEB-PROJECT-006` 描述你在项目中遇到的一个复杂交互组件（如可拖拽、可缩放），你是如何实现的？
- **关联题目**：`WEB-SCENE-018` 场景：需要实现一个支持拖拽上传文件的区域，并预览图片，你会如何实现？

### 核心内容

HTML5 拖拽 API 允许元素和文件拖放。通过设置 `draggable="true"` 使元素可拖拽，监听 `dragstart`、`dragend`、`dragover`、`drop` 等事件。`dataTransfer` 对象可传递数据。文件拖拽需从 `dataTransfer.files` 获取。可实现自定义拖拽效果、拖拽上传。注意阻止默认行为。

### 常见考点

- HTML5
- 拖拽
- drag and drop
- 交互组件
- 原生事件
- 第三方库
- 拖拽上传
- FileReader
- 预览

### 优秀回答要点

**WEB-PROJECT-006 参考回答：**

项目需要实现一个可拖拽、缩放的可视化看板。我选择使用 interact.js 库简化手势处理。难点：1. 缩放时保持子元素比例，使用 CSS transform 处理；2. 边界限制，监听 dragmove 事件限制坐标；3. 多个元素交互时避免事件冲突，通过 stopPropagation 和标识区分；4. 性能优化，使用 requestAnimationFrame 批量更新位置。

**WEB-SCENE-018 参考回答：**

实现拖拽上传：绑定 drop 事件，获取 e.dataTransfer.files，遍历文件并校验类型大小。使用 FormData 上传，配合 XMLHttpRequest 显示进度。预览：使用 FileReader 读取为 dataURL 或 createObjectURL，创建 img 元素显示。注意释放 blob URL。

**学习建议**：练习实现一个简单的拖拽列表，理解事件顺序。

---

## 地理定位 API

- **知识块 ID**：`WEB-HTML-010`
- **标签**：HTML5、Geolocation、定位
- **关联题目**：`WEB-SCENE-005` 场景：项目需要适配不同屏幕（PC 和移动端），你如何实现响应式布局？

### 核心内容

Geolocation API 用于获取用户地理位置（经度、纬度）。通过 `navigator.geolocation.getCurrentPosition()` 获取当前位置，`watchPosition()` 持续监听。需要用户授权。可用于 LBS 服务、天气应用。注意隐私和降级处理。

### 常见考点

- HTML5
- Geolocation
- 定位
- 响应式
- 媒体查询
- rem
- 视口

### 优秀回答要点

**WEB-SCENE-005 参考回答：**

项目采用 rem 方案：设置根字体大小为视口宽度的 1/10（如 10vw），使用 postcss-pxtorem 自动将 px 转 rem。对特殊屏幕尺寸，结合媒体查询微调样式。同时使用 flexible 库设置 dpr。PC 端则限制最大宽度，使用流式布局。确保设计稿按 750px 标注。

**学习建议**：了解 API 用法，注意 HTTPS 环境下才能稳定使用。

---

## History API 与前端路由

- **知识块 ID**：`WEB-HTML-011`
- **标签**：HTML5、History API、pushState、replaceState
- **关联题目**：`WEB-BASE-040` 请说明前端路由的实现原理，包括 hash 模式和 history 模式。

### 核心内容

History API 允许在不刷新页面的情况下修改浏览器历史记录和 URL。`pushState(state, title, url)` 添加新记录，`replaceState` 替换当前记录。`popstate` 事件监听浏览器前进后退。配合前端路由可实现单页应用（SPA）的“伪导航”。注意 history 模式需要服务器配置 fallback。

### 常见考点

- HTML5
- History API
- pushState
- replaceState
- 前端路由
- hash
- history API

### 优秀回答要点

**WEB-BASE-040 参考回答：**

hash 模式通过监听 hash 变化实现，兼容性好，无需后端配置；history 模式使用 History API 改变 URL 而不刷新页面，更美观，但需服务器配置 fallback 到 index.html。路由匹配后渲染对应组件，实现单页应用导航。

**学习建议**：对比 hash 路由，掌握 history 模式的优缺点。

---

## display 属性详解

- **知识块 ID**：`WEB-CSS-001`
- **标签**：CSS、display、block、inline、inline-block
- **关联题目**：`WEB-BASE-002` CSS 中，请解释 display 的常用属性值及其作用。

### 核心内容

`display` 控制元素的盒类型。`block` 元素独占一行，可设宽高；`inline` 元素同行排列，宽高由内容撑开，不可设宽高；`inline-block` 同行排列但可设宽高；`none` 隐藏元素且不占位；`flex` 和 `grid` 创建弹性/网格容器。理解每个值对布局的影响是 CSS 基础。

### 常见考点

- CSS
- display
- block
- inline
- inline-block

### 优秀回答要点

**WEB-BASE-002 参考回答：**

display 常用属性值：block（块级元素，独占一行，可设宽高）、inline（内联元素，同行排列，宽高由内容撑开）、inline-block（同行排列但可设宽高）、none（隐藏元素，不占位）、flex（弹性布局）、grid（网格布局）。例如：导航栏常用 inline-block 或 flex，整体布局用 grid。

**学习建议**：练习用不同 display 实现导航栏、卡片等常见布局。

---

## CSS 盒模型与 box-sizing

- **知识块 ID**：`WEB-CSS-002`
- **标签**：CSS、盒模型、box-sizing、content-box、border-box
- **关联题目**：`WEB-BASE-005` 解释 CSS 盒模型，以及如何通过 box-sizing 切换盒模型。

### 核心内容

标准盒模型（content-box）中，`width/height` 只包含内容，`padding` 和 `border` 额外增加总宽高。怪异盒模型（border-box）中，`width/height` 包含内容、内边距和边框，总宽固定。通过 `box-sizing` 切换。开发中常用 `* { box-sizing: border-box; }` 统一模型，避免手动计算。

### 常见考点

- CSS
- 盒模型
- box-sizing
- content-box
- border-box

### 优秀回答要点

**WEB-BASE-005 参考回答：**

标准盒模型（content-box）：width/height 只包含内容，padding+border 额外增加总宽高。怪异盒模型（border-box）：width/height 包含内容、padding、border。通过 box-sizing: border-box 切换，可以避免手动计算宽高，通常全局设置 `* { box-sizing: border-box; }` 使布局更可控。

**学习建议**：用不同盒模型绘制元素，观察尺寸变化，理解实际应用场景。

---

## position 定位全解

- **知识块 ID**：`WEB-CSS-003`
- **标签**：CSS、position、relative、absolute、fixed、sticky
- **关联题目**：`WEB-BASE-010` 解释 CSS 中 position 属性的几个值（static, relative, absolute, fixed, sticky）及其区别。
- **关联题目**：`WEB-BASE-033` 请解释 CSS 中 position: sticky 的用法和生效条件。

### 核心内容

`position` 控制元素定位方式。`static` 默认；`relative` 相对自身原位置偏移，占位保留；`absolute` 相对最近的非 static 祖先定位，脱离文档流；`fixed` 相对视口固定，脱离文档流；`sticky` 粘性定位，在跨越阈值前为 relative，之后变为 fixed，需配合 `top` 等使用。理解每种定位的参考系和影响。

### 常见考点

- CSS
- position
- relative
- absolute
- fixed
- sticky
- 定位
- 粘性定位
- 滚动

### 优秀回答要点

**WEB-BASE-010 参考回答：**

static（默认，不定位）、relative（相对自身原位置偏移，原占位保留）、absolute（相对于最近的非 static 祖先定位，若无则相对视口，脱离文档流）、fixed（相对于视口固定，脱离文档流）、sticky（粘性定位，基于滚动，当元素到达设定阈值时变为 fixed 效果，但受父容器限制）。例如：导航栏滚动时吸附顶部常用 sticky。

**WEB-BASE-033 参考回答：**

sticky 粘性定位在元素跨越指定阈值前为相对定位，超过后变为固定定位。生效条件：必须设置 top/left/bottom/right 之一；父容器不能 overflow:hidden；元素高度小于父容器高度。常用于吸顶导航、表格标题。

**学习建议**：练习用 absolute 实现弹窗，用 sticky 实现吸顶导航。

---

## CSS 选择器优先级

- **知识块 ID**：`WEB-CSS-004`
- **标签**：CSS、选择器优先级、权重
- **关联题目**：`WEB-BASE-022` 请解释 CSS 选择器的优先级是如何计算的？

### 核心内容

优先级权重：!important &gt; 行内样式 &gt; ID 选择器（100）&gt; 类/伪类/属性选择器（10）&gt; 标签/伪元素（1）&gt; 通配符（0）。相同权重后定义的覆盖。!important 应谨慎使用。组合选择器权重叠加计算，如 `#nav .item` 权重 100+10=110。

### 常见考点

- CSS
- 选择器优先级
- 权重

### 优秀回答要点

**WEB-BASE-022 参考回答：**

CSS 优先级权重：行内样式（1000）&gt; ID 选择器（100）&gt; 类/伪类/属性选择器（10）&gt; 标签/伪元素（1）&gt; 通配符（0）。相同权重后定义的覆盖。!important 最高，但应谨慎使用。例如 `#nav .item` 权重 100+10=110，`div.item` 权重 1+10=11，故前者优先。

**学习建议**：做几个优先级计算练习，理解浏览器如何确定最终样式。

---

## 浮动与清除浮动

- **知识块 ID**：`WEB-CSS-005`
- **标签**：CSS、float、clear、BFC
- **关联题目**：`WEB-BASE-005` 解释 CSS 盒模型，以及如何通过 box-sizing 切换盒模型。
- **关联题目**：`WEB-BASE-024` 请解释什么是回流（重排）和重绘，以及如何避免？

### 核心内容

`float` 使元素脱离文档流，向左或向右浮动，周围文字环绕。浮动元素会导致父容器高度塌陷。清除浮动的方法：1. 父容器使用 `overflow: hidden` 触发 BFC；2. 在末尾添加 `clear: both` 的元素；3. 使用伪元素 `::after` 设置 clear。现代布局更推荐 flex 或 grid。

### 常见考点

- CSS
- float
- clear
- BFC
- 盒模型
- box-sizing
- content-box
- border-box
- 浏览器渲染
- 回流
- 重绘
- 性能优化

### 优秀回答要点

**WEB-BASE-005 参考回答：**

标准盒模型（content-box）：width/height 只包含内容，padding+border 额外增加总宽高。怪异盒模型（border-box）：width/height 包含内容、padding、border。通过 box-sizing: border-box 切换，可以避免手动计算宽高，通常全局设置 `* { box-sizing: border-box; }` 使布局更可控。

**WEB-BASE-024 参考回答：**

回流（重排）指计算布局位置和几何信息，重绘指绘制像素。减少方式：1. 合并多次样式修改为一次；2. 使用 `transform` 代替 `left/top` 动画；3. 批量操作 DOM（使用 `documentFragment`）；4. 避免频繁读取引起回流的属性（如 offsetHeight）；5. 将动画元素设为 `position: fixed/absolute` 脱离文档流。

**学习建议**：复习 BFC 概念，实践清除浮动的多种方式。

---

## Flex 布局详解

- **知识块 ID**：`WEB-CSS-006`
- **标签**：CSS、flex、弹性布局、justify-content、align-items
- **关联题目**：`WEB-BASE-002` CSS 中，请解释 display 的常用属性值及其作用。
- **关联题目**：`WEB-SCENE-005` 场景：项目需要适配不同屏幕（PC 和移动端），你如何实现响应式布局？

### 核心内容

Flex 是一维布局模型，通过容器属性（`display: flex`）控制子项排列。常用属性：`flex-direction` 主轴方向，`justify-content` 主轴对齐，`align-items` 交叉轴对齐，`flex-wrap` 换行。子项属性：`flex-grow`、`flex-shrink`、`flex-basis` 控制弹性。适合导航、卡片、垂直居中。

### 常见考点

- CSS
- flex
- 弹性布局
- justify-content
- align-items
- display
- block
- inline
- inline-block
- 响应式
- 媒体查询
- rem
- 视口

### 优秀回答要点

**WEB-BASE-002 参考回答：**

display 常用属性值：block（块级元素，独占一行，可设宽高）、inline（内联元素，同行排列，宽高由内容撑开）、inline-block（同行排列但可设宽高）、none（隐藏元素，不占位）、flex（弹性布局）、grid（网格布局）。例如：导航栏常用 inline-block 或 flex，整体布局用 grid。

**WEB-SCENE-005 参考回答：**

项目采用 rem 方案：设置根字体大小为视口宽度的 1/10（如 10vw），使用 postcss-pxtorem 自动将 px 转 rem。对特殊屏幕尺寸，结合媒体查询微调样式。同时使用 flexible 库设置 dpr。PC 端则限制最大宽度，使用流式布局。确保设计稿按 750px 标注。

**学习建议**：手写常见布局（如圣杯、双飞翼），掌握 flex 各属性的效果。

---

## Grid 布局详解

- **知识块 ID**：`WEB-CSS-007`
- **标签**：CSS、grid、网格布局、grid-template
- **关联题目**：`WEB-BASE-002` CSS 中，请解释 display 的常用属性值及其作用。
- **关联题目**：`WEB-SCENE-005` 场景：项目需要适配不同屏幕（PC 和移动端），你如何实现响应式布局？

### 核心内容

Grid 是二维布局系统，通过 `display: grid` 定义网格容器。`grid-template-columns/rows` 定义行列大小，`gap` 定义间距。子项通过 `grid-column/row` 指定跨列跨行。可实现复杂页面结构，如 Dashboard、相册。与 flex 结合使用更佳。

### 常见考点

- CSS
- grid
- 网格布局
- grid-template
- display
- block
- inline
- inline-block
- 响应式
- 媒体查询
- rem
- 视口

### 优秀回答要点

**WEB-BASE-002 参考回答：**

display 常用属性值：block（块级元素，独占一行，可设宽高）、inline（内联元素，同行排列，宽高由内容撑开）、inline-block（同行排列但可设宽高）、none（隐藏元素，不占位）、flex（弹性布局）、grid（网格布局）。例如：导航栏常用 inline-block 或 flex，整体布局用 grid。

**WEB-SCENE-005 参考回答：**

项目采用 rem 方案：设置根字体大小为视口宽度的 1/10（如 10vw），使用 postcss-pxtorem 自动将 px 转 rem。对特殊屏幕尺寸，结合媒体查询微调样式。同时使用 flexible 库设置 dpr。PC 端则限制最大宽度，使用流式布局。确保设计稿按 750px 标注。

**学习建议**：用 grid 重构一个复杂页面，理解隐式网格和显式网格。

---

## 响应式设计与媒体查询

- **知识块 ID**：`WEB-CSS-008`
- **标签**：CSS、响应式、媒体查询、@media
- **关联题目**：`WEB-SCENE-005` 场景：项目需要适配不同屏幕（PC 和移动端），你如何实现响应式布局？

### 核心内容

响应式设计通过媒体查询根据设备特性（宽度、分辨率等）应用不同样式。常用 `@media (max-width: 768px) { ... }` 设置断点。结合视口 `<meta name="viewport">` 控制缩放。移动端优先写法先定义基础样式，再通过 `min-width` 逐渐增强。

### 常见考点

- CSS
- 响应式
- 媒体查询
- @media
- rem
- 视口

### 优秀回答要点

**WEB-SCENE-005 参考回答：**

项目采用 rem 方案：设置根字体大小为视口宽度的 1/10（如 10vw），使用 postcss-pxtorem 自动将 px 转 rem。对特殊屏幕尺寸，结合媒体查询微调样式。同时使用 flexible 库设置 dpr。PC 端则限制最大宽度，使用流式布局。确保设计稿按 750px 标注。

**学习建议**：分析知名网站响应式实现，自己练习断点设计。

---

## 移动端适配方案（rem/vw）

- **知识块 ID**：`WEB-CSS-009`
- **标签**：CSS、rem、vw、移动端适配
- **关联题目**：`WEB-SCENE-005` 场景：项目需要适配不同屏幕（PC 和移动端），你如何实现响应式布局？

### 核心内容

移动端适配常用 rem 方案：设置根元素字体为视口宽度的 1/10（如 10vw），开发时按设计稿（750px）写 px，通过 postcss-pxtorem 自动转 rem。vw 方案直接用视口单位，但存在兼容性问题。还需处理 1px 边框、高清图适配。

### 常见考点

- CSS
- rem
- vw
- 移动端适配
- 响应式
- 媒体查询
- 视口

### 优秀回答要点

**WEB-SCENE-005 参考回答：**

项目采用 rem 方案：设置根字体大小为视口宽度的 1/10（如 10vw），使用 postcss-pxtorem 自动将 px 转 rem。对特殊屏幕尺寸，结合媒体查询微调样式。同时使用 flexible 库设置 dpr。PC 端则限制最大宽度，使用流式布局。确保设计稿按 750px 标注。

**学习建议**：了解两种方案的原理，用工具链实现一个简单的适配示例。

---

## 1px 边框问题解决方案

- **知识块 ID**：`WEB-CSS-010`
- **标签**：CSS、1px、移动端、retina
- **关联题目**：`WEB-SCENE-005` 场景：项目需要适配不同屏幕（PC 和移动端），你如何实现响应式布局？

### 核心内容

在高分辨率屏幕下，CSS 1px 可能显得过粗。解决方案：1. 使用 `transform: scale(0.5)` 对伪元素缩放；2. 用 `box-shadow` 模拟；3. 设置 `viewport` 的 `initial-scale=0.5`；4. 用图片代替。常用第一种，结合媒体查询适配不同 dpr。

### 常见考点

- CSS
- 1px
- 移动端
- retina
- 响应式
- 媒体查询
- rem
- 视口

### 优秀回答要点

**WEB-SCENE-005 参考回答：**

项目采用 rem 方案：设置根字体大小为视口宽度的 1/10（如 10vw），使用 postcss-pxtorem 自动将 px 转 rem。对特殊屏幕尺寸，结合媒体查询微调样式。同时使用 flexible 库设置 dpr。PC 端则限制最大宽度，使用流式布局。确保设计稿按 750px 标注。

**学习建议**：练习用伪元素和 scale 实现高清 1px 边框。

---

## CSS 预处理器（Sass/Less）核心特性

- **知识块 ID**：`WEB-CSS-011`
- **标签**：CSS预处理器、Sass、Less、变量、混合
- **关联题目**：`WEB-BASE-028` 解释 CSS 预处理器（Sass/Less）的主要功能和优势。

### 核心内容

预处理器扩展 CSS，提供变量（`$color`）、嵌套（`&`）、混合（`@mixin`）、继承（`@extend`）、函数等，提高可维护性。Sass 有 SCSS 和缩进语法，Less 语法更接近 CSS。最终编译为普通 CSS。需配置构建工具（如 webpack）处理。

### 常见考点

- CSS预处理器
- Sass
- Less
- 变量
- 混合

### 优秀回答要点

**WEB-BASE-028 参考回答：**

CSS 预处理器（如 Sass、Less）为 CSS 添加编程特性：变量（统一管理颜色、尺寸）、嵌套（减少重复父选择器）、混合（mixin）复用样式、函数计算、继承等。例如 Sass 中 `$primary-color: #333;`，`.btn { color: $primary-color; }`。它们需编译为普通 CSS 使用，提升可维护性和开发效率。

**学习建议**：将现有 CSS 改写为 SCSS 或 Less，体会工程化优势。

---

## CSS 变量（自定义属性）

- **知识块 ID**：`WEB-CSS-012`
- **标签**：CSS、变量、自定义属性
- **关联题目**：`WEB-PROJECT-015` 你在项目中如何实现自定义主题（如主题换肤）？

### 核心内容

CSS 变量以 `--` 开头定义，通过 `var()` 引用，可动态修改，实现主题切换。作用域基于元素，优先级由层叠决定。JS 可通过 `element.style.setProperty('--color', newColor)` 修改。兼容性良好，适合换肤方案。

### 常见考点

- CSS
- 变量
- 自定义属性
- 主题换肤
- CSS 变量
- 动态加载样式

### 优秀回答要点

**WEB-PROJECT-015 参考回答：**

项目采用 CSS 变量方式实现主题换肤。在根元素定义一组颜色变量（如 `--primary-color`），组件中使用 var() 引用。切换时通过 JavaScript 修改 `document.documentElement.style.setProperty('--primary-color', newColor)`。同时支持预设主题（深色、浅色）。对于第三方组件库，使用其提供的动态主题 API（如 Ant Design 的 `ConfigProvider`）。

**学习建议**：实现一个简单的主题切换器，理解变量作用域。

---

## 主题换肤实现方案

- **知识块 ID**：`WEB-CSS-013`
- **标签**：主题换肤、CSS变量、动态加载
- **关联题目**：`WEB-PROJECT-015` 你在项目中如何实现自定义主题（如主题换肤）？

### 核心内容

换肤方案：1. CSS 变量 + JS 修改变量值；2. 生成多份主题样式，通过切换 `className` 或 `link` 动态加载；3. 使用预处理器编译多主题。CSS 变量方案最轻量，配合 `document.documentElement.style.setProperty` 实时生效。注意兼容性降级。

### 常见考点

- 主题换肤
- CSS变量
- 动态加载
- CSS 变量
- 动态加载样式

### 优秀回答要点

**WEB-PROJECT-015 参考回答：**

项目采用 CSS 变量方式实现主题换肤。在根元素定义一组颜色变量（如 `--primary-color`），组件中使用 var() 引用。切换时通过 JavaScript 修改 `document.documentElement.style.setProperty('--primary-color', newColor)`。同时支持预设主题（深色、浅色）。对于第三方组件库，使用其提供的动态主题 API（如 Ant Design 的 `ConfigProvider`）。

**学习建议**：实践用 CSS 变量实现暗黑模式切换。

---

## CSS 动画与过渡

- **知识块 ID**：`WEB-CSS-014`
- **标签**：CSS、transition、animation、关键帧
- **关联题目**：`WEB-SCENE-002` 场景：移动端 H5 页面，需要实现一个左右滑动的轮播图，支持自动播放和手势滑动，你如何实现？
- **关联题目**：`WEB-SCENE-006` 场景：一个复杂单页应用，路由切换时页面内容白屏时间较长，你如何定位和优化？

### 核心内容

`transition` 用于平滑改变 CSS 属性值，需指定属性、时长、缓动函数。`animation` 结合 `@keyframes` 定义多阶段动画，可循环、反向。常用 `transform` 属性（translate、scale、rotate）提升性能（避免重排）。注意硬件加速。

### 常见考点

- CSS
- transition
- animation
- 关键帧
- 轮播图
- 滑动
- touch事件
- 动画
- 路由切换
- 性能优化
- 代码分割
- 预加载

### 优秀回答要点

**WEB-SCENE-002 参考回答：**

实现原生 JS 轮播：通过监听 touch 事件，记录起始坐标，计算移动距离，实时更新容器的 transform 偏移。滑动结束后根据偏移量和阈值切换到上一张/下一张。自动播放通过 setInterval，触摸时暂停，松手后重新计时。需要考虑边界（首尾停止拖动）和回弹效果。使用 CSS transition 实现平滑动画。

**WEB-SCENE-006 参考回答：**

首先用 Lighthouse 和 Performance 工具分析，发现主要是打包文件过大。优化：路由懒加载，将每个页面组件单独打包。使用 Webpack 的魔法注释，配合 prefetch 预加载下一个可能页面的资源。添加骨架屏占位，减少白屏感。开启 gzip 压缩，利用浏览器缓存。

**学习建议**：制作一个简单的加载动画或轮播图效果。

---

## CSS transform 详解

- **知识块 ID**：`WEB-CSS-015`
- **标签**：CSS、transform、变形
- **关联题目**：`WEB-BASE-024` 请解释什么是回流（重排）和重绘，以及如何避免？
- **关联题目**：`WEB-SCENE-002` 场景：移动端 H5 页面，需要实现一个左右滑动的轮播图，支持自动播放和手势滑动，你如何实现？

### 核心内容

`transform` 允许对元素进行平移、旋转、缩放、倾斜。常用函数：`translate()`、`rotate()`、`scale()`、`skew()`。可组合使用，通过 `transform-origin` 改变基点。配合过渡可制作平滑动画。由于不触发重排，性能较好。

### 常见考点

- CSS
- transform
- 变形
- 浏览器渲染
- 回流
- 重绘
- 性能优化
- 轮播图
- 滑动
- touch事件
- 动画

### 优秀回答要点

**WEB-BASE-024 参考回答：**

回流（重排）指计算布局位置和几何信息，重绘指绘制像素。减少方式：1. 合并多次样式修改为一次；2. 使用 `transform` 代替 `left/top` 动画；3. 批量操作 DOM（使用 `documentFragment`）；4. 避免频繁读取引起回流的属性（如 offsetHeight）；5. 将动画元素设为 `position: fixed/absolute` 脱离文档流。

**WEB-SCENE-002 参考回答：**

实现原生 JS 轮播：通过监听 touch 事件，记录起始坐标，计算移动距离，实时更新容器的 transform 偏移。滑动结束后根据偏移量和阈值切换到上一张/下一张。自动播放通过 setInterval，触摸时暂停，松手后重新计时。需要考虑边界（首尾停止拖动）和回弹效果。使用 CSS transition 实现平滑动画。

**学习建议**：练习用 transform 实现卡片翻转效果。

---

## 回流（重排）与重绘

- **知识块 ID**：`WEB-CSS-016`
- **标签**：浏览器渲染、回流、重绘、性能优化
- **关联题目**：`WEB-BASE-024` 请解释什么是回流（重排）和重绘，以及如何避免？
- **关联题目**：`WEB-BASE-029` 请说明前端性能优化的常用手段，包括网络层面和渲染层面。

### 核心内容

回流（重排）指布局变化（尺寸、位置）导致浏览器重新计算元素位置，开销大。重绘指外观变化（颜色、背景）但不影响布局。回流一定引起重绘，重绘不一定回流。避免频繁操作 DOM，批量修改样式，使用 `transform` 代替位置动画，读写 offset 属性会强制回流。

### 常见考点

- 浏览器渲染
- 回流
- 重绘
- 性能优化
- 前端性能优化
- 懒加载
- 资源压缩
- CDN
- 缓存

### 优秀回答要点

**WEB-BASE-024 参考回答：**

回流（重排）指计算布局位置和几何信息，重绘指绘制像素。减少方式：1. 合并多次样式修改为一次；2. 使用 `transform` 代替 `left/top` 动画；3. 批量操作 DOM（使用 `documentFragment`）；4. 避免频繁读取引起回流的属性（如 offsetHeight）；5. 将动画元素设为 `position: fixed/absolute` 脱离文档流。

**WEB-BASE-029 参考回答：**

前端性能优化：网络层面：1. 合并文件、CSS Sprite；2. 启用 Gzip/Brotli 压缩；3. 使用 CDN 加速；4. 强缓存与协商缓存；5. 使用 HTTP/2。渲染层面：1. 减少 DOM 操作；2. 懒加载图片/组件；3. 代码分割（Webpack）；4. 服务端渲染/静态生成；5. 使用 `will-change` 优化动画；6. 预加载关键资源。

**学习建议**：学习使用 Chrome Performance 工具分析回流情况。

---

## HTML5 &lt;main&gt; 标签语义化

- **知识块 ID**：`WEB-HTML-012`
- **标签**：HTML5、语义化标签、main
- **关联题目**：`WEB-BASE-001` HTML5 中新增了哪些语义化标签？请举例说明。

### 核心内容

&lt;main&gt; 标签表示文档或应用的主体内容，每个页面只能使用一次，且不应包含在 &lt;header&gt;、&lt;footer&gt;、&lt;aside&gt; 等中。它有助于屏幕阅读器直接跳转到主要内容，提升可访问性和 SEO。

### 常见考点

- HTML5
- 语义化标签
- main
- header
- footer
- article

### 优秀回答要点

**WEB-BASE-001 参考回答：**

HTML5 新增的语义化标签包括 `<header>`（页眉）、`<footer>`（页脚）、`<article>`（独立文章）、`<section>`（文档区块）、`<nav>`（导航）、`<aside>`（侧边栏）等。它们使代码结构更清晰，有利于 SEO 和可访问性，便于开发者理解和维护。

**学习建议**：在页面结构中使用 &lt;main&gt; 包裹核心内容，并配合 ARIA role="main" 增强兼容性。

---

## HTML5 &lt;figure&gt; 与 &lt;figcaption&gt;

- **知识块 ID**：`WEB-HTML-013`
- **标签**：HTML5、语义化标签、figure、figcaption
- **关联题目**：`WEB-BASE-001` HTML5 中新增了哪些语义化标签？请举例说明。

### 核心内容

&lt;figure&gt; 用于包裹独立的流内容（如图片、图表、代码段），&lt;figcaption&gt; 为其添加标题说明。两者组合使内容与标题语义关联，便于屏幕阅读器解析。

### 常见考点

- HTML5
- 语义化标签
- figure
- figcaption
- header
- footer
- article

### 优秀回答要点

**WEB-BASE-001 参考回答：**

HTML5 新增的语义化标签包括 `<header>`（页眉）、`<footer>`（页脚）、`<article>`（独立文章）、`<section>`（文档区块）、`<nav>`（导航）、`<aside>`（侧边栏）等。它们使代码结构更清晰，有利于 SEO 和可访问性，便于开发者理解和维护。

**学习建议**：为文档中的插图使用 &lt;figure&gt; 和 &lt;figcaption&gt;，而非普通 &lt;div&gt;。

---

## HTML5 &lt;mark&gt; 标签

- **知识块 ID**：`WEB-HTML-014`
- **标签**：HTML5、语义化标签、mark
- **关联题目**：`WEB-BASE-001` HTML5 中新增了哪些语义化标签？请举例说明。

### 核心内容

&lt;mark&gt; 用于高亮显示与当前上下文相关的文本，例如搜索结果中的关键词。默认样式为黄色背景，可通过 CSS 修改。它提供了比 &lt;span&gt; 更丰富的语义。

### 常见考点

- HTML5
- 语义化标签
- mark
- header
- footer
- article

### 优秀回答要点

**WEB-BASE-001 参考回答：**

HTML5 新增的语义化标签包括 `<header>`（页眉）、`<footer>`（页脚）、`<article>`（独立文章）、`<section>`（文档区块）、`<nav>`（导航）、`<aside>`（侧边栏）等。它们使代码结构更清晰，有利于 SEO 和可访问性，便于开发者理解和维护。

**学习建议**：在搜索结果页面使用 &lt;mark&gt; 包裹匹配关键词，增强可读性。

---

## HTML5 &lt;time&gt; 标签

- **知识块 ID**：`WEB-HTML-015`
- **标签**：HTML5、语义化标签、time
- **关联题目**：`WEB-BASE-001` HTML5 中新增了哪些语义化标签？请举例说明。

### 核心内容

&lt;time&gt; 用于表示时间或日期，可配合 datetime 属性提供机器可读的格式，便于搜索引擎和日历应用解析。

### 常见考点

- HTML5
- 语义化标签
- time
- header
- footer
- article

### 优秀回答要点

**WEB-BASE-001 参考回答：**

HTML5 新增的语义化标签包括 `<header>`（页眉）、`<footer>`（页脚）、`<article>`（独立文章）、`<section>`（文档区块）、`<nav>`（导航）、`<aside>`（侧边栏）等。它们使代码结构更清晰，有利于 SEO 和可访问性，便于开发者理解和维护。

**学习建议**：在博客文章发布日期使用 &lt;time datetime="2025-03-18"&gt;2025年3月18日&lt;/time&gt;。

---

## HTML5 &lt;progress&gt; 与 &lt;meter&gt;

- **知识块 ID**：`WEB-HTML-016`
- **标签**：HTML5、表单、progress、meter
- **关联题目**：`WEB-PROJECT-003` 描述你在项目中实现的一个复杂表单，并说明如何做表单验证和性能优化。

### 核心内容

&lt;progress&gt; 表示任务的完成进度（如文件上传），&lt;meter&gt; 表示已知范围内的标量测量（如磁盘使用量）。两者均可通过 JavaScript 动态更新，提升用户体验。

### 常见考点

- HTML5
- 表单
- progress
- meter
- 验证
- 性能优化
- v-model
- 受控组件

### 优秀回答要点

**WEB-PROJECT-003 参考回答：**

在项目中实现了一个多步骤报名表单，包含用户信息、地址、上传等。使用 Vue 的 VeeValidate 配合 yup 做校验，实现字段级错误提示。性能优化：对输入验证使用防抖，减少校验触发频率；表单项过多时，使用虚拟滚动；对于动态增加的表单项，使用唯一 key 避免重新渲染。

**学习建议**：用 &lt;progress&gt; 实现上传进度条，用 &lt;meter&gt; 显示内存使用率。

---

## Canvas 高级：像素操作与图像处理

- **知识块 ID**：`WEB-HTML-017`
- **标签**：HTML5、canvas、像素
- **关联题目**：`WEB-SCENE-016` 场景：实现一个类似 CodePen 的在线代码编辑器，需要实时预览 HTML/CSS/JS，你如何设计？

### 核心内容

通过 getImageData 和 putImageData 可以获取和修改画布像素数据，实现滤镜、灰度、反色等效果。注意跨域限制和性能问题。

### 常见考点

- HTML5
- canvas
- 像素
- 在线编辑器
- iframe
- 实时预览
- 沙箱

### 优秀回答要点

**WEB-SCENE-016 参考回答：**

采用 iframe，将用户编辑的 HTML、CSS、JS 拼接成完整文档，通过 iframe.srcdoc 或 blob URL 注入。使用 sandbox 属性限制权限（如 allow-scripts）。为减少卡顿，使用防抖延迟更新。CSS 和 JS 需考虑作用域隔离（如 CSS 加前缀，JS 使用 iframe 内 window）。

**学习建议**：实现一个简单的灰度滤镜，理解像素遍历和操作。

---

## SVG 动画（SMIL 与 CSS）

- **知识块 ID**：`WEB-HTML-018`
- **标签**：HTML5、SVG、动画
- **关联题目**：`WEB-SCENE-017` 场景：实现一个星级评分组件，支持半星和只读/可编辑状态，你会如何设计？

### 核心内容

SVG 动画可通过 SMIL（&lt;animate&gt; 标签）或 CSS 动画实现。SMIL 可直接在 SVG 内定义动画，但现代浏览器支持有限；CSS 动画更灵活，支持交互。

### 常见考点

- HTML5
- SVG
- 动画
- 评分
- 组件
- 半星

### 优秀回答要点

**WEB-SCENE-017 参考回答：**

设计一个 StarRating 组件，接收 value 和 max 分数。通过计算每个星星的填充宽度（(value - index) * 100%）实现半星，使用字体图标或 SVG 作为背景。可编辑时监听点击事件，计算点击位置对应的分数，触发 change 事件。只读时禁用交互。

**学习建议**：用 CSS 为 SVG 图标添加 hover 旋转动画。

---

## BFC（块级格式化上下文）详解

- **知识块 ID**：`WEB-CSS-017`
- **标签**：CSS、BFC、格式化上下文
- **关联题目**：`WEB-BASE-005` 解释 CSS 盒模型，以及如何通过 box-sizing 切换盒模型。
- **关联题目**：`WEB-BASE-024` 请解释什么是回流（重排）和重绘，以及如何避免？

### 核心内容

BFC 是页面中独立渲染区域，内部元素不影响外部。触发 BFC 的条件：float 不为 none、overflow 为 auto/scroll/hidden、display 为 inline-block/flow-root、position 为 absolute/fixed。BFC 可解决外边距折叠、清除浮动、自适应两栏布局。

### 常见考点

- CSS
- BFC
- 格式化上下文
- 盒模型
- box-sizing
- content-box
- border-box
- 浏览器渲染
- 回流
- 重绘
- 性能优化

### 优秀回答要点

**WEB-BASE-005 参考回答：**

标准盒模型（content-box）：width/height 只包含内容，padding+border 额外增加总宽高。怪异盒模型（border-box）：width/height 包含内容、padding、border。通过 box-sizing: border-box 切换，可以避免手动计算宽高，通常全局设置 `* { box-sizing: border-box; }` 使布局更可控。

**WEB-BASE-024 参考回答：**

回流（重排）指计算布局位置和几何信息，重绘指绘制像素。减少方式：1. 合并多次样式修改为一次；2. 使用 `transform` 代替 `left/top` 动画；3. 批量操作 DOM（使用 `documentFragment`）；4. 避免频繁读取引起回流的属性（如 offsetHeight）；5. 将动画元素设为 `position: fixed/absolute` 脱离文档流。

**学习建议**：利用 BFC 实现两栏自适应布局，并验证外边距折叠问题。

---

## CSS 层叠上下文与 z-index

- **知识块 ID**：`WEB-CSS-018`
- **标签**：CSS、层叠上下文、z-index
- **关联题目**：`WEB-BASE-010` 解释 CSS 中 position 属性的几个值（static, relative, absolute, fixed, sticky）及其区别。

### 核心内容

层叠上下文是元素在 Z 轴上的层级，由特定属性触发（position 非 static + z-index、opacity &lt;1、transform 等）。z-index 仅在同一个层叠上下文中比较，理解层叠顺序（背景、边框、负 z-index、块级、浮动、内联、定位、正 z-index）有助于解决层级错乱。

### 常见考点

- CSS
- 层叠上下文
- z-index
- position
- 定位
- relative
- absolute
- fixed
- sticky

### 优秀回答要点

**WEB-BASE-010 参考回答：**

static（默认，不定位）、relative（相对自身原位置偏移，原占位保留）、absolute（相对于最近的非 static 祖先定位，若无则相对视口，脱离文档流）、fixed（相对于视口固定，脱离文档流）、sticky（粘性定位，基于滚动，当元素到达设定阈值时变为 fixed 效果，但受父容器限制）。例如：导航栏滚动时吸附顶部常用 sticky。

**学习建议**：用绝对定位元素创建弹窗，注意父容器层叠上下文对 z-index 的影响。

---

## CSS 滚动捕捉（Scroll Snap）

- **知识块 ID**：`WEB-CSS-019`
- **标签**：CSS、滚动、scroll-snap
- **关联题目**：`WEB-SCENE-002` 场景：移动端 H5 页面，需要实现一个左右滑动的轮播图，支持自动播放和手势滑动，你如何实现？

### 核心内容

scroll-snap-type 和 scroll-snap-align 可实现类似轮播图的分页滚动效果，让滚动后自动对齐到指定元素，提升交互体验。支持水平/垂直方向，可配合 scroll-padding 调整对齐位置。

### 常见考点

- CSS
- 滚动
- scroll-snap
- 轮播图
- 滑动
- touch事件
- 动画

### 优秀回答要点

**WEB-SCENE-002 参考回答：**

实现原生 JS 轮播：通过监听 touch 事件，记录起始坐标，计算移动距离，实时更新容器的 transform 偏移。滑动结束后根据偏移量和阈值切换到上一张/下一张。自动播放通过 setInterval，触摸时暂停，松手后重新计时。需要考虑边界（首尾停止拖动）和回弹效果。使用 CSS transition 实现平滑动画。

**学习建议**：实现一个横向滚动图片列表，每次滚动停止时对齐到图片中央。

---

## CSS 滤镜（filter）

- **知识块 ID**：`WEB-CSS-020`
- **标签**：CSS、滤镜、filter
- **关联题目**：`WEB-SCENE-006` 场景：一个复杂单页应用，路由切换时页面内容白屏时间较长，你如何定位和优化？

### 核心内容

filter 属性可对元素应用模糊、灰度、亮度、对比度等效果，如 filter: blur(5px)。可配合过渡实现动态效果，性能较好，但可能影响渲染层。

### 常见考点

- CSS
- 滤镜
- filter
- 路由切换
- 性能优化
- 代码分割
- 预加载

### 优秀回答要点

**WEB-SCENE-006 参考回答：**

首先用 Lighthouse 和 Performance 工具分析，发现主要是打包文件过大。优化：路由懒加载，将每个页面组件单独打包。使用 Webpack 的魔法注释，配合 prefetch 预加载下一个可能页面的资源。添加骨架屏占位，减少白屏感。开启 gzip 压缩，利用浏览器缓存。

**学习建议**：给图片添加灰度滤镜，鼠标悬停时还原彩色。

---

## CSS 混合模式（mix-blend-mode）

- **知识块 ID**：`WEB-CSS-021`
- **标签**：CSS、混合模式、mix-blend-mode
- **关联题目**：`WEB-SCENE-006` 场景：一个复杂单页应用，路由切换时页面内容白屏时间较长，你如何定位和优化？

### 核心内容

mix-blend-mode 控制元素内容与背景的混合方式（如叠加、正片叠底），常用于创意设计。background-blend-mode 用于背景图层间的混合。

### 常见考点

- CSS
- 混合模式
- mix-blend-mode
- 路由切换
- 性能优化
- 代码分割
- 预加载

### 优秀回答要点

**WEB-SCENE-006 参考回答：**

首先用 Lighthouse 和 Performance 工具分析，发现主要是打包文件过大。优化：路由懒加载，将每个页面组件单独打包。使用 Webpack 的魔法注释，配合 prefetch 预加载下一个可能页面的资源。添加骨架屏占位，减少白屏感。开启 gzip 压缩，利用浏览器缓存。

**学习建议**：制作一个文字与背景融合的视觉效果。

---

## CSS 自定义属性（变量）作用域与继承

- **知识块 ID**：`WEB-CSS-022`
- **标签**：CSS、变量、自定义属性
- **关联题目**：`WEB-PROJECT-015` 你在项目中如何实现自定义主题（如主题换肤）？

### 核心内容

CSS 变量可定义在任意元素上，子元素继承。可通过媒体查询动态改变，JS 可实时修改。与预处理器变量不同，它是动态的，支持运行时切换。

### 常见考点

- CSS
- 变量
- 自定义属性
- 主题换肤
- CSS 变量
- 动态加载样式

### 优秀回答要点

**WEB-PROJECT-015 参考回答：**

项目采用 CSS 变量方式实现主题换肤。在根元素定义一组颜色变量（如 `--primary-color`），组件中使用 var() 引用。切换时通过 JavaScript 修改 `document.documentElement.style.setProperty('--primary-color', newColor)`。同时支持预设主题（深色、浅色）。对于第三方组件库，使用其提供的动态主题 API（如 Ant Design 的 `ConfigProvider`）。

**学习建议**：使用 CSS 变量实现响应式主题，在移动端改变字体大小。

---

## CSS 容器查询（Container Queries）

- **知识块 ID**：`WEB-CSS-023`
- **标签**：CSS、容器查询、@container
- **关联题目**：`WEB-SCENE-005` 场景：项目需要适配不同屏幕（PC 和移动端），你如何实现响应式布局？

### 核心内容

容器查询允许根据父容器尺寸而非视口来应用样式，是实现真正组件级响应的利器。语法：@container (min-width: 300px) { ... }，需先在父容器设置 container-type。

### 常见考点

- CSS
- 容器查询
- @container
- 响应式
- 媒体查询
- rem
- 视口

### 优秀回答要点

**WEB-SCENE-005 参考回答：**

项目采用 rem 方案：设置根字体大小为视口宽度的 1/10（如 10vw），使用 postcss-pxtorem 自动将 px 转 rem。对特殊屏幕尺寸，结合媒体查询微调样式。同时使用 flexible 库设置 dpr。PC 端则限制最大宽度，使用流式布局。确保设计稿按 750px 标注。

**学习建议**：实现一个卡片组件，根据容器宽度改变布局。

---

## CSS 子网格（subgrid）

- **知识块 ID**：`WEB-CSS-024`
- **标签**：CSS、grid、subgrid
- **关联题目**：`WEB-BASE-002` CSS 中，请解释 display 的常用属性值及其作用。

### 核心内容

subgrid 使子网格继承父网格的行列定义，用于对齐嵌套元素。需在子元素的 display: grid 上设置 grid-template-rows: subgrid 等。

### 常见考点

- CSS
- grid
- subgrid
- display
- block
- inline
- inline-block

### 优秀回答要点

**WEB-BASE-002 参考回答：**

display 常用属性值：block（块级元素，独占一行，可设宽高）、inline（内联元素，同行排列，宽高由内容撑开）、inline-block（同行排列但可设宽高）、none（隐藏元素，不占位）、flex（弹性布局）、grid（网格布局）。例如：导航栏常用 inline-block 或 flex，整体布局用 grid。

**学习建议**：用 subgrid 实现表头与内容列对齐的表格。

---

## CSS 逻辑属性（logical properties）

- **知识块 ID**：`WEB-CSS-025`
- **标签**：CSS、逻辑属性、writing-mode
- **关联题目**：`WEB-SCENE-005` 场景：项目需要适配不同屏幕（PC 和移动端），你如何实现响应式布局？

### 核心内容

逻辑属性（如 margin-inline-start）替代物理属性（如 margin-left），适应不同书写模式（如 RTL 布局）。可简化国际化适配。

### 常见考点

- CSS
- 逻辑属性
- writing-mode
- 响应式
- 媒体查询
- rem
- 视口

### 优秀回答要点

**WEB-SCENE-005 参考回答：**

项目采用 rem 方案：设置根字体大小为视口宽度的 1/10（如 10vw），使用 postcss-pxtorem 自动将 px 转 rem。对特殊屏幕尺寸，结合媒体查询微调样式。同时使用 flexible 库设置 dpr。PC 端则限制最大宽度，使用流式布局。确保设计稿按 750px 标注。

**学习建议**：用逻辑属性重构一个多语言页面，支持阿拉伯语从右向左布局。

---
