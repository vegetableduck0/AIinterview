# Vue 框架

> 岗位：Web 前端开发工程师  
> 数据来源：`docs/knowledge_webfront.xlsx` 知识库 + `docs/question_webfront.xlsx` 题库  
> 本文聚合知识块：21 条

---

## Vue 生命周期钩子详解

- **知识块 ID**：`WEB-VUE-001`
- **标签**：Vue、生命周期、created、mounted
- **关联题目**：`WEB-BASE-007` 简述 Vue 的生命周期钩子及其作用。

### 核心内容

Vue 生命周期钩子：`beforeCreate`（实例初始化前，无法访问 data）、`created`（可访问 data，但未挂载 DOM）、`mounted`（挂载 DOM 后可操作）、`beforeUpdate`、`updated`、`beforeDestroy`（销毁前清理）、`destroyed`。`keep-alive` 组件有 `activated` 和 `deactivated`。理解钩子触发时机有助于在合适阶段做操作。

### 常见考点

- Vue
- 生命周期
- created
- mounted

### 优秀回答要点

**WEB-BASE-007 参考回答：**

Vue 生命周期钩子：beforeCreate（实例初始化前，无法访问 data）、created（可访问 data，但未挂载 DOM）、mounted（挂载 DOM 后可操作）、beforeUpdate、updated、beforeDestroy（销毁前清理）、destroyed。例如：created 中请求初始数据，mounted 中操作 DOM 或集成第三方库，beforeDestroy 中清除定时器。

**学习建议**：在组件中打印各钩子执行顺序，观察父子组件钩子顺序。

---

## Vue 响应式原理（Vue 2 vs Vue 3）

- **知识块 ID**：`WEB-VUE-002`
- **标签**：Vue、响应式原理、Object.defineProperty、Proxy
- **关联题目**：`WEB-BASE-012` 什么是 Vue 中的响应式原理？请简要描述其实现方式。

### 核心内容

Vue 2 使用 `Object.defineProperty` 递归劫持 data 属性，为每个属性创建 Dep 收集依赖，属性变化时通知 Watcher 更新。对数组，重写了 7 个变异方法。缺陷：无法检测对象属性的添加/删除，需用 `Vue.set`。Vue 3 使用 `Proxy` 代理整个对象，可直接监听新增属性和数组索引/长度变化，性能更好，且支持 Map、Set。

### 常见考点

- Vue
- 响应式原理
- Object.defineProperty
- Proxy

### 优秀回答要点

**WEB-BASE-012 参考回答：**

Vue 2 响应式通过 `Object.defineProperty` 递归劫持 data 对象的属性，为每个属性创建 Dep 收集依赖（Watcher），属性变化时通知 Watcher 更新视图。对数组，重写了 7 个变异方法。Vue 3 使用 `Proxy` 代理整个对象，可直接监听新增属性和数组索引/长度变化，性能更好。

**学习建议**：手写一个极简的响应式系统，理解依赖收集和派发更新。

---

## Vue 模板语法与指令

- **知识块 ID**：`WEB-VUE-003`
- **标签**：Vue、指令、v-bind、v-model
- **关联题目**：`WEB-BASE-007` 简述 Vue 的生命周期钩子及其作用。
- **关联题目**：`WEB-PROJECT-003` 描述你在项目中实现的一个复杂表单，并说明如何做表单验证和性能优化。

### 核心内容

Vue 模板基于 HTML，提供数据绑定和指令。插值 `{{ }}` 显示数据。指令：`v-bind` 动态绑定属性（简写 `:`），`v-model` 双向绑定（常用于表单），`v-on` 绑定事件（简写 `@`），`v-for` 列表渲染，`v-if`/`v-else`/`v-show` 条件渲染。模板中可写简单表达式，但复杂逻辑应放到计算属性或方法中。

### 常见考点

- Vue
- 指令
- v-bind
- v-model
- 生命周期
- created
- mounted
- 表单
- 验证
- 性能优化
- 受控组件

### 优秀回答要点

**WEB-BASE-007 参考回答：**

Vue 生命周期钩子：beforeCreate（实例初始化前，无法访问 data）、created（可访问 data，但未挂载 DOM）、mounted（挂载 DOM 后可操作）、beforeUpdate、updated、beforeDestroy（销毁前清理）、destroyed。例如：created 中请求初始数据，mounted 中操作 DOM 或集成第三方库，beforeDestroy 中清除定时器。

**WEB-PROJECT-003 参考回答：**

在项目中实现了一个多步骤报名表单，包含用户信息、地址、上传等。使用 Vue 的 VeeValidate 配合 yup 做校验，实现字段级错误提示。性能优化：对输入验证使用防抖，减少校验触发频率；表单项过多时，使用虚拟滚动；对于动态增加的表单项，使用唯一 key 避免重新渲染。

**学习建议**：用 Vue 创建一个简单的表单，练习各种指令。

---

## v-if 与 v-show 区别

- **知识块 ID**：`WEB-VUE-004`
- **标签**：Vue、v-if、v-show、条件渲染
- **关联题目**：`WEB-BASE-018` 请说明 Vue 中 v-if 和 v-show 的区别，以及各自的使用场景。

### 核心内容

`v-if` 是真正的条件渲染，确保在切换时销毁/重建组件，有更高的切换开销；`v-show` 只是简单的 CSS `display` 切换，始终渲染，初始开销高但切换开销低。频繁切换用 `v-show`，运行时条件少变用 `v-if`。`v-if` 可配合 `v-else` 使用，`v-show` 不支持 `<template>` 标签。

### 常见考点

- Vue
- v-if
- v-show
- 条件渲染

### 优秀回答要点

**WEB-BASE-018 参考回答：**

v-if 是真正的条件渲染，确保在切换时销毁/重建事件监听和子组件，有更高的切换开销；v-show 只是简单的 CSS display 切换，始终渲染，初始开销高但切换开销低。因此，频繁切换显示隐藏的场景（如 tab 切换）适合 v-show；运行时条件很少改变（如权限控制）适合 v-if。

**学习建议**：写一个 Tab 切换组件，分别用 v-if 和 v-show 实现，观察 DOM 变化。

---

## Vue 中 key 的作用

- **知识块 ID**：`WEB-VUE-005`
- **标签**：Vue、key、虚拟DOM、diff算法
- **关联题目**：`WEB-BASE-026` Vue 中 key 的作用是什么？为什么不能用 index 作为 key？

### 核心内容

`key` 是给虚拟 DOM 的唯一标识，用于在 diff 中判断节点是否可以复用。使用 `index` 作为 `key` 可能导致问题：列表顺序变化（如排序、增删）时，`index` 会变，导致错误复用组件，引发渲染错误（如输入框内容错位）。推荐使用唯一 `id`（如数据 `id`）作为 `key`。

### 常见考点

- Vue
- key
- 虚拟DOM
- diff算法

### 优秀回答要点

**WEB-BASE-026 参考回答：**

key 是给虚拟 DOM 的唯一标识，用于在 diff 中判断节点是否可以复用。使用 index 作为 key 时，如果列表顺序变化（如排序、增删），index 会变，导致 React/Vue 错误地复用组件，可能引发渲染错误（如输入框内容错位）。推荐使用唯一 id（如数据 id）作为 key。

**学习建议**：模拟一个列表，在中间插入一项，观察用 index 和 id 作为 key 的表现差异。

---

## Vue computed 与 watch

- **知识块 ID**：`WEB-VUE-006`
- **标签**：computed、watch、响应式
- **关联题目**：`WEB-BASE-035` 请解释 Vue 中 computed 和 watch 的区别及适用场景。

### 核心内容

`computed` 基于依赖缓存，只有依赖变化才重新计算，适合模板中复杂逻辑。`watch` 监听特定数据变化执行异步或开销大的操作，适合监听路由、请求数据。`computed` 必须有返回值，`watch` 可执行副作用。注意 `computed` 不能执行异步，`watch` 可深度监听（`deep`）。

### 常见考点

- computed
- watch
- 响应式

### 优秀回答要点

**WEB-BASE-035 参考回答：**

computed 依赖响应式属性自动计算，有缓存，适合模板中复杂逻辑。watch 监听指定数据变化，适合异步或需要旧值的操作。例如：fullName 用 computed，搜索框用 watch 防抖请求。

**学习建议**：用 computed 实现姓名拼接，用 watch 监听输入变化并发送请求。

---

## Vue 组件通信方式

- **知识块 ID**：`WEB-VUE-007`
- **标签**：Vue、组件通信、props、emit、event bus、vuex
- **关联题目**：`WEB-PROJECT-001` 在你的前端项目中，你是如何管理全局状态（如用户信息、主题）的？

### 核心内容

Vue 组件通信方式：1. `props` / `$emit`（父子）；2. `$parent` / `$children`（父子，不推荐）；3. `provide` / `inject`（跨多层级）；4. 事件总线（`EventBus`，`$on` / `$emit`）；5. Vuex（全局状态管理）；6. `ref` 直接调用子组件方法；7. `slot` 插槽内容分发。

### 常见考点

- Vue
- 组件通信
- props
- emit
- event bus
- vuex
- 状态管理
- Vuex
- Redux
- 全局变量

### 优秀回答要点

**WEB-PROJECT-001 参考回答：**

在项目中，我使用 Vuex（或 Pinia）管理全局状态。将状态按模块拆分（如 user、settings、cart），通过 mutations 同步修改，actions 处理异步逻辑（如登录请求）。使用插件如 vuex-persistedstate 将用户 token 和主题保存到 localStorage，实现页面刷新后状态恢复。

**学习建议**：实现一个购物车组件，练习父子通信和 Vuex。

---

## Vue 插槽（slot）

- **知识块 ID**：`WEB-VUE-008`
- **标签**：Vue、插槽、slot、作用域插槽
- **关联题目**：`WEB-BASE-026` Vue 中 key 的作用是什么？为什么不能用 index 作为 key？
- **关联题目**：`WEB-PROJECT-006` 描述你在项目中遇到的一个复杂交互组件（如可拖拽、可缩放），你是如何实现的？

### 核心内容

插槽用于父组件向子组件分发内容。默认插槽 `<slot></slot>`，具名插槽 `<slot name="header"></slot>`，父组件用 `v-slot` 指定。作用域插槽让子组件将数据暴露给父组件，父组件可定制渲染内容。适用于表格列自定义、列表项模板等。

### 常见考点

- Vue
- 插槽
- slot
- 作用域插槽
- key
- 虚拟DOM
- diff算法
- 拖拽
- 交互组件
- 原生事件
- 第三方库

### 优秀回答要点

**WEB-BASE-026 参考回答：**

key 是给虚拟 DOM 的唯一标识，用于在 diff 中判断节点是否可以复用。使用 index 作为 key 时，如果列表顺序变化（如排序、增删），index 会变，导致 React/Vue 错误地复用组件，可能引发渲染错误（如输入框内容错位）。推荐使用唯一 id（如数据 id）作为 key。

**WEB-PROJECT-006 参考回答：**

项目需要实现一个可拖拽、缩放的可视化看板。我选择使用 interact.js 库简化手势处理。难点：1. 缩放时保持子元素比例，使用 CSS transform 处理；2. 边界限制，监听 dragmove 事件限制坐标；3. 多个元素交互时避免事件冲突，通过 stopPropagation 和标识区分；4. 性能优化，使用 requestAnimationFrame 批量更新位置。

**学习建议**：封装一个通用表格组件，通过作用域插槽让调用方自定义列渲染。

---

## Vue nextTick 原理与使用

- **知识块 ID**：`WEB-VUE-009`
- **标签**：Vue、nextTick、异步更新
- **关联题目**：`WEB-BASE-031` 请说明 Vue 中 nextTick 的作用及原理。

### 核心内容

Vue 中数据变化后不会立即更新 DOM，而是开启一个队列，同一事件循环内多次数据变更被合并，然后异步更新。`nextTick` 接收回调，在下一次 DOM 更新循环结束后执行，可获取更新后的 DOM。其内部优先使用 `Promise.then` 微任务，降级使用 `MutationObserver`、`setImmediate`、`setTimeout`。

### 常见考点

- Vue
- nextTick
- 异步更新

### 优秀回答要点

**WEB-BASE-031 参考回答：**

Vue 中数据变化后不会立即更新 DOM，而是开启一个队列，同一事件循环内多次数据变更会被合并，然后异步更新。`nextTick` 接收回调，在下一次 DOM 更新循环结束后执行，可获取更新后的 DOM。其内部优先使用 Promise.then 微任务，降级使用 MutationObserver、setImmediate、setTimeout。

**学习建议**：在 created 钩子中使用 nextTick 获取 DOM，理解其必要性。

---

## Vue 自定义指令

- **知识块 ID**：`WEB-VUE-010`
- **标签**：Vue、自定义指令、directive
- **关联题目**：`WEB-SCENE-001` 场景：实现一个图片懒加载指令，当图片进入视口时加载真实图片，你如何设计？

### 核心内容

自定义指令用于对普通 DOM 元素进行底层操作。全局注册 `Vue.directive()`，局部注册 `directives` 选项。钩子函数：`bind`、`inserted`、`update`、`componentUpdated`、`unbind`。可接受参数、修饰符。常用于权限控制、图片懒加载、点击外部等。

### 常见考点

- Vue
- 自定义指令
- directive
- 懒加载
- IntersectionObserver
- 指令

### 优秀回答要点

**WEB-SCENE-001 参考回答：**

设计一个 Vue 自定义指令 `v-lazy`。在 mounted 中创建 IntersectionObserver，观察图片元素，当可见时，将 data-src 赋给 src，并停止观察。如果浏览器不支持，降级为监听 scroll 事件（加节流）计算位置。同时处理加载失败时显示占位图，组件销毁时断开 observer。

**学习建议**：实现一个 v-focus 指令，在元素插入时自动获得焦点。

---

## Vue 混入（mixin）

- **知识块 ID**：`WEB-VUE-011`
- **标签**：Vue、mixin、混入
- **关联题目**：`WEB-PROJECT-004` 你在项目中如何实现权限控制（如页面权限、按钮权限）？

### 核心内容

mixin 可以将多个组件共享的逻辑分发。一个 mixin 对象包含任意组件选项，组件使用 mixins 选项合并。合并策略：data 递归合并，钩子函数合并为数组，其他选项（如 methods）冲突时取组件内优先。适用于权限验证、全局方法、数据埋点等。但过多使用可能导致命名冲突和来源不清。

### 常见考点

- Vue
- mixin
- 混入
- 权限控制
- 路由守卫
- 自定义指令
- 角色

### 优秀回答要点

**WEB-PROJECT-004 参考回答：**

项目采用 RBAC 模型。登录后后端返回用户角色和权限标识列表。路由权限：通过路由守卫 beforeEach，动态筛选可访问路由，并递归生成侧边栏。按钮权限：封装自定义指令 `v-permission`，传入权限标识，无权限时隐藏或禁用按钮。同时使用 mixin 或 composable 提供 `hasPermission` 函数。

**学习建议**：将用户权限校验逻辑抽离为 mixin，在多个组件中使用。

---

## Vue 路由（vue-router）配置与导航守卫

- **知识块 ID**：`WEB-VUE-012`
- **标签**：Vue Router、路由、导航守卫
- **关联题目**：`WEB-PROJECT-004` 你在项目中如何实现权限控制（如页面权限、按钮权限）？

### 核心内容

vue-router 是 Vue 官方路由。基本配置：`routes` 数组定义路径与组件映射，`router-view` 显示。导航守卫：全局前置守卫 `beforeEach`、解析守卫 `beforeResolve`、后置守卫 `afterEach`；路由独享守卫 `beforeEnter`；组件内守卫 `beforeRouteEnter`、`beforeRouteUpdate`、`beforeRouteLeave`。用于权限控制、登录验证。

### 常见考点

- Vue Router
- 路由
- 导航守卫
- 权限控制
- 路由守卫
- 自定义指令
- 角色

### 优秀回答要点

**WEB-PROJECT-004 参考回答：**

项目采用 RBAC 模型。登录后后端返回用户角色和权限标识列表。路由权限：通过路由守卫 beforeEach，动态筛选可访问路由，并递归生成侧边栏。按钮权限：封装自定义指令 `v-permission`，传入权限标识，无权限时隐藏或禁用按钮。同时使用 mixin 或 composable 提供 `hasPermission` 函数。

**学习建议**：实现一个需要登录权限的路由，使用 beforeEach 跳转登录页。

---

## Vuex 状态管理

- **知识块 ID**：`WEB-VUE-013`
- **标签**：Vuex、状态管理、store、mutation、action
- **关联题目**：`WEB-PROJECT-001` 在你的前端项目中，你是如何管理全局状态（如用户信息、主题）的？

### 核心内容

Vuex 是 Vue 官方状态管理库，核心概念：`state` 数据源，`getters` 派生状态，`mutations` 同步修改 state，`actions` 提交 mutation 可包含异步操作，`modules` 模块化。遵循单向数据流：组件 dispatch action → action commit mutation → mutation 修改 state → 视图更新。

### 常见考点

- Vuex
- 状态管理
- store
- mutation
- action
- Redux
- 全局变量

### 优秀回答要点

**WEB-PROJECT-001 参考回答：**

在项目中，我使用 Vuex（或 Pinia）管理全局状态。将状态按模块拆分（如 user、settings、cart），通过 mutations 同步修改，actions 处理异步逻辑（如登录请求）。使用插件如 vuex-persistedstate 将用户 token 和主题保存到 localStorage，实现页面刷新后状态恢复。

**学习建议**：用 Vuex 管理一个购物车的状态，实现添加、删除、结算。

---

## Vue3 组合式 API（Composition API）

- **知识块 ID**：`WEB-VUE-014`
- **标签**：Vue3、组合式API、setup、ref、reactive
- **关联题目**：`WEB-BASE-012` 什么是 Vue 中的响应式原理？请简要描述其实现方式。
- **关联题目**：`WEB-SCENE-011` 场景：团队需要从 Vue 2 迁移到 Vue 3，你如何制定迁移计划？

### 核心内容

Vue3 组合式 API 将相关逻辑组织在一起。`setup` 函数在组件创建前执行，返回对象供模板使用。`ref` 创建基本类型响应式数据，`reactive` 创建对象响应式。`computed` 和 `watch` 以函数形式使用。`生命周期钩子` 以 `onX` 形式使用。组合式 API 解决了选项式 API 逻辑分散的问题，更利于复用。

### 常见考点

- Vue3
- 组合式API
- setup
- ref
- reactive
- Vue
- 响应式原理
- Object.defineProperty
- Proxy
- Vue 3
- 迁移
- 兼容
- 组合式 API

### 优秀回答要点

**WEB-BASE-012 参考回答：**

Vue 2 响应式通过 `Object.defineProperty` 递归劫持 data 对象的属性，为每个属性创建 Dep 收集依赖（Watcher），属性变化时通知 Watcher 更新视图。对数组，重写了 7 个变异方法。Vue 3 使用 `Proxy` 代理整个对象，可直接监听新增属性和数组索引/长度变化，性能更好。

**WEB-SCENE-011 参考回答：**

迁移计划：1. 升级 Vue CLI 和相关依赖；2. 运行迁移工具检查兼容性问题；3. 逐步重构：先使用 @vue/compat 模式让 Vue 2 和 3 共存，逐步将组件改为组合式 API；4. 替换第三方库为兼容版本；5. 全面测试，最终移除兼容层。

**学习建议**：将一个选项式 API 组件改写为组合式 API，体会差异。

---

## Vue3 新特性（Teleport、Suspense）

- **知识块 ID**：`WEB-VUE-015`
- **标签**：Vue3、Teleport、Suspense
- **关联题目**：`WEB-SCENE-011` 场景：团队需要从 Vue 2 迁移到 Vue 3，你如何制定迁移计划？

### 核心内容

`Teleport` 可以将组件内容渲染到指定 DOM 节点（如 body），常用于模态框、通知。`Suspense` 用于处理异步组件，可以在等待时显示 fallback 内容，需配合异步组件和 `setup` 返回 Promise。这些特性增强了 Vue 的灵活性和用户体验。

### 常见考点

- Vue3
- Teleport
- Suspense
- Vue 3
- 迁移
- 兼容
- 组合式 API

### 优秀回答要点

**WEB-SCENE-011 参考回答：**

迁移计划：1. 升级 Vue CLI 和相关依赖；2. 运行迁移工具检查兼容性问题；3. 逐步重构：先使用 @vue/compat 模式让 Vue 2 和 3 共存，逐步将组件改为组合式 API；4. 替换第三方库为兼容版本；5. 全面测试，最终移除兼容层。

**学习建议**：用 Teleport 实现一个全局弹窗组件。

---

## Vue 性能优化（keep-alive、异步组件）

- **知识块 ID**：`WEB-VUE-016`
- **标签**：Vue、性能优化、keep-alive、异步组件
- **关联题目**：`WEB-PROJECT-005` 你在项目中如何优化首屏加载速度？请列出具体措施。

### 核心内容

`keep-alive` 缓存动态组件，避免重复渲染，适用于 tabs、路由切换。异步组件：通过 `defineAsyncComponent` 或路由懒加载，按需加载组件，减少首屏体积。此外，避免不必要的响应式数据，使用 `v-once` 渲染静态内容，合理使用 `computed` 缓存。

### 常见考点

- Vue
- 性能优化
- keep-alive
- 异步组件
- 首屏优化
- 懒加载
- 预渲染
- SSR
- 分包

### 优秀回答要点

**WEB-PROJECT-005 参考回答：**

项目首屏优化：1. 路由懒加载，按需加载组件；2. 使用 Webpack 分包策略，提取公共库到 vendor；3. 图片懒加载并采用 webp 格式；4. 开启 Gzip 压缩；5. 静态资源上传 CDN；6. 关键 CSS 内联；7. 使用预渲染（prerender-spa-plugin）生成静态页面，减少白屏时间。

**学习建议**：在项目中为路由配置懒加载，并观察打包后的文件。

---

## Vue 3 响应式原理：Proxy 与 Reflect

- **知识块 ID**：`WEB-VUE-017`
- **标签**：Vue3、响应式、Proxy
- **关联题目**：`WEB-BASE-012` 什么是 Vue 中的响应式原理？请简要描述其实现方式。

### 核心内容

Vue 3 使用 Proxy 代理对象，可拦截多种操作（get、set、has、deleteProperty 等）。Reflect 用于执行默认操作，保证 this 正确。依赖收集在 get 中，触发更新在 set 中。

### 常见考点

- Vue3
- 响应式
- Proxy
- Vue
- 响应式原理
- Object.defineProperty

### 优秀回答要点

**WEB-BASE-012 参考回答：**

Vue 2 响应式通过 `Object.defineProperty` 递归劫持 data 对象的属性，为每个属性创建 Dep 收集依赖（Watcher），属性变化时通知 Watcher 更新视图。对数组，重写了 7 个变异方法。Vue 3 使用 `Proxy` 代理整个对象，可直接监听新增属性和数组索引/长度变化，性能更好。

**学习建议**：阅读 Vue 3 响应式源码，理解 track 和 trigger 的实现。

---

## Vue 3 编译优化：静态提升与补丁标志

- **知识块 ID**：`WEB-VUE-018`
- **标签**：Vue3、编译优化
- **关联题目**：`WEB-BASE-012` 什么是 Vue 中的响应式原理？请简要描述其实现方式。

### 核心内容

Vue 3 编译器会提升静态节点（hoistStatic），避免每次渲染重新创建。为动态节点添加补丁标志（PatchFlags），减少 diff 时需要对比的属性。

### 常见考点

- Vue3
- 编译优化
- Vue
- 响应式原理
- Object.defineProperty
- Proxy

### 优秀回答要点

**WEB-BASE-012 参考回答：**

Vue 2 响应式通过 `Object.defineProperty` 递归劫持 data 对象的属性，为每个属性创建 Dep 收集依赖（Watcher），属性变化时通知 Watcher 更新视图。对数组，重写了 7 个变异方法。Vue 3 使用 `Proxy` 代理整个对象，可直接监听新增属性和数组索引/长度变化，性能更好。

**学习建议**：查看 Vue 3 模板编译后的渲染函数，观察静态提升。

---

## Vue 3 中的 Fragment 与 Teleport

- **知识块 ID**：`WEB-VUE-019`
- **标签**：Vue3、Fragment、Teleport
- **关联题目**：`WEB-SCENE-011` 场景：团队需要从 Vue 2 迁移到 Vue 3，你如何制定迁移计划？

### 核心内容

Vue 3 组件支持多根节点（Fragment），无需额外包裹元素。Teleport 可将内容传送到指定 DOM 位置，常用于模态框。

### 常见考点

- Vue3
- Fragment
- Teleport
- Vue 3
- 迁移
- 兼容
- 组合式 API

### 优秀回答要点

**WEB-SCENE-011 参考回答：**

迁移计划：1. 升级 Vue CLI 和相关依赖；2. 运行迁移工具检查兼容性问题；3. 逐步重构：先使用 @vue/compat 模式让 Vue 2 和 3 共存，逐步将组件改为组合式 API；4. 替换第三方库为兼容版本；5. 全面测试，最终移除兼容层。

**学习建议**：用 Teleport 实现一个全局提示组件，挂载到 body 下。

---

## Vue 自定义渲染器（Renderer）

- **知识块 ID**：`WEB-VUE-020`
- **标签**：Vue、渲染器、跨平台
- **关联题目**：`WEB-BASE-021` 什么是前端工程化？列举你熟悉的前端工程化工具并说明作用。

### 核心内容

Vue 的 @vue/runtime-core 提供平台无关的渲染器 API，可创建自定义渲染器（如 Canvas 渲染器）。通过 createRenderer 传入节点操作即可。

### 常见考点

- Vue
- 渲染器
- 跨平台
- 前端工程化
- Webpack
- Babel
- ESLint
- 模块化

### 优秀回答要点

**WEB-BASE-021 参考回答：**

前端工程化是指通过工具、规范、流程提升开发效率、代码质量和可维护性。常用工具：Webpack（模块打包、资源处理）、Babel（ES6+ 转译）、ESLint（代码检查）、Prettier（代码格式化）、Husky（Git 钩子）、Jest（单元测试）。它们帮助统一代码风格、自动化构建、处理兼容性等。

**学习建议**：尝试写一个简单的 Canvas 渲染器，渲染 Vue 组件到 canvas。

---

## Vuex 与 Pinia 对比

- **知识块 ID**：`WEB-VUE-021`
- **标签**：Vuex、Pinia、状态管理
- **关联题目**：`WEB-PROJECT-001` 在你的前端项目中，你是如何管理全局状态（如用户信息、主题）的？

### 核心内容

Pinia 是 Vue 3 官方推荐状态管理，相比 Vuex 更轻量，去除了 mutations，支持组合式 API，TypeScript 支持更好。Vuex 5 也计划合并 Pinia 的优点。

### 常见考点

- Vuex
- Pinia
- 状态管理
- Redux
- 全局变量

### 优秀回答要点

**WEB-PROJECT-001 参考回答：**

在项目中，我使用 Vuex（或 Pinia）管理全局状态。将状态按模块拆分（如 user、settings、cart），通过 mutations 同步修改，actions 处理异步逻辑（如登录请求）。使用插件如 vuex-persistedstate 将用户 token 和主题保存到 localStorage，实现页面刷新后状态恢复。

**学习建议**：将一个小型 Vuex 项目迁移到 Pinia，体验差异。

---
