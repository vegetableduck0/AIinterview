# React 框架

> 岗位：Web 前端开发工程师  
> 数据来源：`docs/knowledge_webfront.xlsx` 知识库 + `docs/question_webfront.xlsx` 题库  
> 本文聚合知识块：23 条

---

## React JSX 语法

- **知识块 ID**：`WEB-REACT-001`
- **标签**：React、JSX、语法糖、Babel
- **关联题目**：`WEB-BASE-008` 请解释 React 中的 JSX 是什么？它如何被浏览器解析？

### 核心内容

JSX 是 JavaScript 的语法扩展，允许在 JavaScript 中写类似 HTML 的标记。浏览器不直接支持，需通过 Babel 编译为 `React.createElement(type, props, ...children)` 调用，返回 React 元素对象。JSX 中可嵌入表达式 `{}`，属性名用驼峰（如 `className`），且必须闭合。

### 常见考点

- React
- JSX
- 语法糖
- Babel

### 优秀回答要点

**WEB-BASE-008 参考回答：**

JSX 是 JavaScript 的语法扩展，允许在 JavaScript 中写类似 HTML 的标记。浏览器不直接支持 JSX，需通过 Babel 等工具编译为 `React.createElement(type, props, ...children)` 调用，返回 React 元素对象。例如 `<div id="app">Hello</div>` 编译为 `React.createElement('div', { id: 'app' }, 'Hello')`。

**学习建议**：使用在线 Babel 工具查看 JSX 编译后的代码。

---

## React 组件（函数组件与类组件）

- **知识块 ID**：`WEB-REACT-002`
- **标签**：React、组件、函数组件、类组件
- **关联题目**：`WEB-BASE-008` 请解释 React 中的 JSX 是什么？它如何被浏览器解析？
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

函数组件是纯函数，接收 `props` 返回 JSX，无状态（Hooks 出现后可有状态）。类组件继承 `React.Component`，必须包含 `render` 方法，有状态和生命周期。Hooks 出现后，函数组件成为主流，但类组件仍需了解。

### 常见考点

- React
- 组件
- 函数组件
- 类组件
- JSX
- 语法糖
- Babel
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-008 参考回答：**

JSX 是 JavaScript 的语法扩展，允许在 JavaScript 中写类似 HTML 的标记。浏览器不直接支持 JSX，需通过 Babel 等工具编译为 `React.createElement(type, props, ...children)` 调用，返回 React 元素对象。例如 `<div id="app">Hello</div>` 编译为 `React.createElement('div', { id: 'app' }, 'Hello')`。

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：分别用函数组件和类组件实现一个计数器。

---

## React props 与 state

- **知识块 ID**：`WEB-REACT-003`
- **标签**：React、props、state
- **关联题目**：`WEB-BASE-008` 请解释 React 中的 JSX 是什么？它如何被浏览器解析？
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

`props` 是父组件传给子组件的只读数据，子组件不可修改。`state` 是组件内部可变数据，通过 `setState` 更新（类组件），或 `useState` Hooks（函数组件）。`setState` 是异步的，可能导致批量更新。理解两者区别有助于组件设计。

### 常见考点

- React
- props
- state
- JSX
- 语法糖
- Babel
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-008 参考回答：**

JSX 是 JavaScript 的语法扩展，允许在 JavaScript 中写类似 HTML 的标记。浏览器不直接支持 JSX，需通过 Babel 等工具编译为 `React.createElement(type, props, ...children)` 调用，返回 React 元素对象。例如 `<div id="app">Hello</div>` 编译为 `React.createElement('div', { id: 'app' }, 'Hello')`。

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：在子组件中修改父组件传来的 props，观察报错。

---

## React setState 特性

- **知识块 ID**：`WEB-REACT-004`
- **标签**：React、setState、异步、批量更新
- **关联题目**：`WEB-BASE-013` React 中 setState 是同步还是异步的？请解释。

### 核心内容

在 React 合成事件和生命周期中，`setState` 是异步的，会进行批量更新，提升性能；在 `setTimeout`、原生事件、Promise 中，`setState` 是同步的（React 17 及之前，React 18 使用 `createRoot` 后自动批处理）。可通过第二个参数回调获取更新后状态。

### 常见考点

- React
- setState
- 异步
- 批量更新

### 优秀回答要点

**WEB-BASE-013 参考回答：**

在 React 合成事件和生命周期钩子中，`setState` 是异步的，会进行批量更新，提升性能；在 `setTimeout`、原生事件、Promise 中，`setState` 是同步的（React 17 及之前，React 18 使用 createRoot 后自动批处理）。可通过第二个参数回调获取更新后状态。设计为异步可避免频繁更新，保证内部一致性。

**学习建议**：在合成事件和 setTimeout 中分别 setState，观察执行顺序。

---

## React 生命周期（旧版 vs 新版）

- **知识块 ID**：`WEB-REACT-005`
- **标签**：React、生命周期
- **关联题目**：`WEB-BASE-013` React 中 setState 是同步还是异步的？请解释。
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

旧版（React 16.3 之前）：`componentWillMount`、`componentDidMount`、`componentWillReceiveProps`、`shouldComponentUpdate`、`componentWillUpdate`、`componentDidUpdate`、`componentWillUnmount`。新版：`getDerivedStateFromProps`、`getSnapshotBeforeUpdate`、`componentDidCatch`，废弃了部分 will 钩子。函数组件使用 `useEffect` 模拟生命周期。

### 常见考点

- React
- 生命周期
- setState
- 异步
- 批量更新
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-013 参考回答：**

在 React 合成事件和生命周期钩子中，`setState` 是异步的，会进行批量更新，提升性能；在 `setTimeout`、原生事件、Promise 中，`setState` 是同步的（React 17 及之前，React 18 使用 createRoot 后自动批处理）。可通过第二个参数回调获取更新后状态。设计为异步可避免频繁更新，保证内部一致性。

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：在类组件中打印新版生命周期钩子执行顺序。

---

## React 事件处理

- **知识块 ID**：`WEB-REACT-006`
- **标签**：React、事件、合成事件
- **关联题目**：`WEB-BASE-008` 请解释 React 中的 JSX 是什么？它如何被浏览器解析？

### 核心内容

React 事件是合成事件（SyntheticEvent），跨浏览器包装，遵循冒泡阶段。事件名采用驼峰（`onClick`），传函数而非字符串。为了性能，React 将事件委托到根元素。可通过 `e.nativeEvent` 访问原生事件。注意事件池机制（在异步中访问事件对象需调用 `e.persist()`）。

### 常见考点

- React
- 事件
- 合成事件
- JSX
- 语法糖
- Babel

### 优秀回答要点

**WEB-BASE-008 参考回答：**

JSX 是 JavaScript 的语法扩展，允许在 JavaScript 中写类似 HTML 的标记。浏览器不直接支持 JSX，需通过 Babel 等工具编译为 `React.createElement(type, props, ...children)` 调用，返回 React 元素对象。例如 `<div id="app">Hello</div>` 编译为 `React.createElement('div', { id: 'app' }, 'Hello')`。

**学习建议**：实现一个带参数的点击事件处理函数。

---

## React 条件渲染与列表渲染

- **知识块 ID**：`WEB-REACT-007`
- **标签**：React、条件渲染、列表渲染、key
- **关联题目**：`WEB-BASE-026` Vue 中 key 的作用是什么？为什么不能用 index 作为 key？
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

条件渲染：使用 `if` 或三元运算符，或 `&&` 运算符。列表渲染：使用 `map` 方法，每个子项需指定唯一的 `key` 属性，帮助 React 识别变化。`key` 在同级中唯一，不宜用 `index`。

### 常见考点

- React
- 条件渲染
- 列表渲染
- key
- Vue
- 虚拟DOM
- diff算法
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-026 参考回答：**

key 是给虚拟 DOM 的唯一标识，用于在 diff 中判断节点是否可以复用。使用 index 作为 key 时，如果列表顺序变化（如排序、增删），index 会变，导致 React/Vue 错误地复用组件，可能引发渲染错误（如输入框内容错位）。推荐使用唯一 id（如数据 id）作为 key。

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：渲染一个列表，并在每个项上绑定点击删除事件。

---

## React 中 key 的作用

- **知识块 ID**：`WEB-REACT-008`
- **标签**：React、key、虚拟DOM、diff算法
- **关联题目**：`WEB-BASE-026` Vue 中 key 的作用是什么？为什么不能用 index 作为 key？

### 核心内容

与 Vue 类似，`key` 帮助 React 在 diff 中识别哪些元素被更改、添加或删除。使用稳定的 `id` 作为 key 可避免不必要的重新渲染和状态错乱。若用 `index`，当列表顺序改变时，key 会变，导致性能下降或 bug。

### 常见考点

- React
- key
- 虚拟DOM
- diff算法
- Vue

### 优秀回答要点

**WEB-BASE-026 参考回答：**

key 是给虚拟 DOM 的唯一标识，用于在 diff 中判断节点是否可以复用。使用 index 作为 key 时，如果列表顺序变化（如排序、增删），index 会变，导致 React/Vue 错误地复用组件，可能引发渲染错误（如输入框内容错位）。推荐使用唯一 id（如数据 id）作为 key。

**学习建议**：在 React 列表中用 index 作为 key，并在中间插入一项，观察输入框内容错乱。

---

## 高阶组件（HOC）

- **知识块 ID**：`WEB-REACT-009`
- **标签**：React、HOC、高阶组件
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

高阶组件是参数为组件，返回新组件的函数。常用于横切关注点（如权限、日志、数据加载）。HOC 不应修改原组件，应通过组合实现。注意命名、静态方法传递、refs 传递。HOC 容易产生嵌套地狱，Hooks 出现后很多场景被替代。

### 常见考点

- React
- HOC
- 高阶组件
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：实现一个 withLoading HOC，为组件添加加载状态。

---

## Render Props

- **知识块 ID**：`WEB-REACT-010`
- **标签**：React、render props
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

Render Props 是一种通过函数 prop 共享代码的模式。组件接收一个返回 React 元素的函数，在渲染时调用该函数，并将内部状态传递过去。比 HOC 更灵活，但可能导致嵌套。典型例子：`<Mouse> {mouse => ...} </Mouse>`。

### 常见考点

- React
- render props
- HOC
- 逻辑复用

### 优秀回答要点

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：实现一个 Mouse 组件，通过 render props 提供鼠标位置。

---

## React Hooks（useState、useEffect）

- **知识块 ID**：`WEB-REACT-011`
- **标签**：React、Hooks、useState、useEffect
- **关联题目**：`WEB-BASE-027` 请说明 React Hooks 中 useState 和 useEffect 的使用及注意事项。

### 核心内容

`useState` 返回状态和更新函数，更新触发重新渲染。`useEffect` 用于处理副作用，接收函数和依赖数组。默认每次渲染后执行，依赖数组为空时只执行一次（类似 `componentDidMount`），返回函数用于清理。注意：Hooks 只能在顶层调用，不能在循环/条件中使用。

### 常见考点

- React
- Hooks
- useState
- useEffect

### 优秀回答要点

**WEB-BASE-027 参考回答：**

useState 返回 [state, setState]，setState 触发重新渲染。useEffect 接收函数和依赖数组，函数在渲染后执行（默认），返回清理函数用于卸载时。注意：1. Hooks 只能在顶层调用；2. useEffect 依赖数组需包含所有外部变量，否则可能闭包陷阱；3. 返回函数中清理定时器或取消订阅。

**学习建议**：用 useEffect 实现一个定时器，并清理。

---

## React Hooks 使用规则

- **知识块 ID**：`WEB-REACT-012`
- **标签**：React、Hooks、规则
- **关联题目**：`WEB-BASE-027` 请说明 React Hooks 中 useState 和 useEffect 的使用及注意事项。

### 核心内容

规则：1. 只在最顶层使用 Hooks，不在循环、条件或嵌套函数中调用；2. 只在 React 函数组件或自定义 Hooks 中调用 Hooks。这些规则保证了 Hooks 的调用顺序稳定，React 才能正确保存状态。可借助 ESLint 插件 `eslint-plugin-react-hooks` 自动检查。

### 常见考点

- React
- Hooks
- 规则
- useState
- useEffect

### 优秀回答要点

**WEB-BASE-027 参考回答：**

useState 返回 [state, setState]，setState 触发重新渲染。useEffect 接收函数和依赖数组，函数在渲染后执行（默认），返回清理函数用于卸载时。注意：1. Hooks 只能在顶层调用；2. useEffect 依赖数组需包含所有外部变量，否则可能闭包陷阱；3. 返回函数中清理定时器或取消订阅。

**学习建议**：故意违反规则，观察 React 报错。

---

## React 性能优化（memo、useMemo、useCallback）

- **知识块 ID**：`WEB-REACT-013`
- **标签**：React、性能优化、memo、useMemo、useCallback
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

`React.memo` 对函数组件进行浅比较 props，避免不必要的渲染。`useMemo` 缓存计算结果，依赖未变时不重新计算。`useCallback` 缓存函数引用，防止子组件因函数引用变化而重渲染。注意不要过度优化，仅在必要时使用。

### 常见考点

- React
- 性能优化
- memo
- useMemo
- useCallback
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：用 React DevTools Profiler 分析组件渲染次数。

---

## React 路由（react-router）配置

- **知识块 ID**：`WEB-REACT-014`
- **标签**：React Router、路由
- **关联题目**：`WEB-BASE-040` 请说明前端路由的实现原理，包括 hash 模式和 history 模式。
- **关联题目**：`WEB-PROJECT-004` 你在项目中如何实现权限控制（如页面权限、按钮权限）？

### 核心内容

react-router-dom 提供了 `BrowserRouter`（history 模式）、`HashRouter`（hash 模式）、`Route`、`Link`、`Switch`（v5）或 `Routes`（v6）等组件。v6 中 `Switch` 替换为 `Routes`，`component` 改为 `element`，嵌套路由更简洁。导航守卫需自定义（如封装 `RequireAuth` 组件）。

### 常见考点

- React Router
- 路由
- 前端路由
- hash
- history API
- 权限控制
- 路由守卫
- 自定义指令
- 角色

### 优秀回答要点

**WEB-BASE-040 参考回答：**

hash 模式通过监听 hash 变化实现，兼容性好，无需后端配置；history 模式使用 History API 改变 URL 而不刷新页面，更美观，但需服务器配置 fallback 到 index.html。路由匹配后渲染对应组件，实现单页应用导航。

**WEB-PROJECT-004 参考回答：**

项目采用 RBAC 模型。登录后后端返回用户角色和权限标识列表。路由权限：通过路由守卫 beforeEach，动态筛选可访问路由，并递归生成侧边栏。按钮权限：封装自定义指令 `v-permission`，传入权限标识，无权限时隐藏或禁用按钮。同时使用 mixin 或 composable 提供 `hasPermission` 函数。

**学习建议**：用 react-router v6 实现一个带有权限控制的路由系统。

---

## Redux 状态管理

- **知识块 ID**：`WEB-REACT-015`
- **标签**：Redux、状态管理、store、reducer、action
- **关联题目**：`WEB-PROJECT-001` 在你的前端项目中，你是如何管理全局状态（如用户信息、主题）的？

### 核心内容

Redux 是独立于 React 的状态管理库，三大原则：单一数据源、state 只读、使用纯函数 reducer 修改。核心：`store`、`action`、`reducer`。配合 `react-redux` 使用，通过 `connect` 或 `useSelector`/`useDispatch` 连接 React。中间件（如 redux-thunk、redux-saga）处理异步。

### 常见考点

- Redux
- 状态管理
- store
- reducer
- action
- Vuex
- 全局变量

### 优秀回答要点

**WEB-PROJECT-001 参考回答：**

在项目中，我使用 Vuex（或 Pinia）管理全局状态。将状态按模块拆分（如 user、settings、cart），通过 mutations 同步修改，actions 处理异步逻辑（如登录请求）。使用插件如 vuex-persistedstate 将用户 token 和主题保存到 localStorage，实现页面刷新后状态恢复。

**学习建议**：用 Redux 实现一个计数器，并添加异步 action。

---

## React Fiber 架构

- **知识块 ID**：`WEB-REACT-016`
- **标签**：React、Fiber、并发模式、可中断渲染
- **关联题目**：`WEB-BASE-032` 请说明 React 中的 Fiber 架构是什么，解决了什么问题？

### 核心内容

React Fiber 是对协调算法的重写，将更新过程拆分为小任务（fiber 节点），每个任务可中断、分片执行，利用浏览器空闲时间。它引入优先级调度，使高优先级更新（如用户输入）能打断低优先级更新（如数据加载），提升响应性。Fiber 采用链表结构，支持暂停、恢复、复用，为并发模式（Concurrent Mode）打下基础。

### 常见考点

- React
- Fiber
- 并发模式
- 可中断渲染

### 优秀回答要点

**WEB-BASE-032 参考回答：**

React Fiber 是对协调算法的重写，将更新过程拆分为小任务（fiber 节点），每个任务可以中断、分片执行，利用浏览器空闲时间。它引入优先级调度，使高优先级更新（如用户输入）能打断低优先级更新（如数据加载），提升响应性。Fiber 采用链表结构，支持暂停、恢复、复用，为并发模式（Concurrent Mode）打下基础。

**学习建议**：阅读相关文章，理解 Fiber 如何实现时间切片。

---

## React Portals

- **知识块 ID**：`WEB-REACT-017`
- **标签**：React、Portals
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

Portals 允许将子节点渲染到父组件之外的 DOM 节点，典型应用是模态框、悬浮球。使用 `ReactDOM.createPortal(child, container)`。事件仍会按 React 树冒泡，不受 DOM 树影响。

### 常见考点

- React
- Portals
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：用 Portal 实现一个全局对话框。

---

## React Refs

- **知识块 ID**：`WEB-REACT-018`
- **标签**：React、refs
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

Refs 提供了一种方式访问 DOM 节点或在 `render` 方法中创建的 React 元素。使用 `React.createRef()`（类组件）或 `useRef`（函数组件）创建。`ref` 属性可附加到 HTML 元素或类组件（函数组件需用 `forwardRef`）。常用于管理焦点、文本选择、媒体播放等。

### 常见考点

- React
- refs
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：实现一个自动聚焦到输入框的组件。

---

## React Hooks 原理：链表与顺序调用

- **知识块 ID**：`WEB-REACT-019`
- **标签**：React、Hooks、原理
- **关联题目**：`WEB-BASE-027` 请说明 React Hooks 中 useState 和 useEffect 的使用及注意事项。

### 核心内容

React 在函数组件内部用链表存储 Hooks（memoizedState），按调用顺序依次取出。因此 Hooks 不能在条件语句中调用，否则顺序错乱。每次渲染都会重新执行所有 Hooks。

### 常见考点

- React
- Hooks
- 原理
- useState
- useEffect

### 优秀回答要点

**WEB-BASE-027 参考回答：**

useState 返回 [state, setState]，setState 触发重新渲染。useEffect 接收函数和依赖数组，函数在渲染后执行（默认），返回清理函数用于卸载时。注意：1. Hooks 只能在顶层调用；2. useEffect 依赖数组需包含所有外部变量，否则可能闭包陷阱；3. 返回函数中清理定时器或取消订阅。

**学习建议**：阅读 React 源码中 ReactFiberHooks 的实现。

---

## useReducer 与 useContext 组合

- **知识块 ID**：`WEB-REACT-020`
- **标签**：React、useReducer、useContext
- **关联题目**：`WEB-BASE-027` 请说明 React Hooks 中 useState 和 useEffect 的使用及注意事项。

### 核心内容

useReducer 管理复杂状态，useContext 跨组件传递。两者结合可模拟小型 Redux，避免 prop drilling。

### 常见考点

- React
- useReducer
- useContext
- Hooks
- useState
- useEffect

### 优秀回答要点

**WEB-BASE-027 参考回答：**

useState 返回 [state, setState]，setState 触发重新渲染。useEffect 接收函数和依赖数组，函数在渲染后执行（默认），返回清理函数用于卸载时。注意：1. Hooks 只能在顶层调用；2. useEffect 依赖数组需包含所有外部变量，否则可能闭包陷阱；3. 返回函数中清理定时器或取消订阅。

**学习建议**：实现一个购物车状态管理，用 useReducer + useContext 在组件间共享。

---

## React 并发模式（Concurrent Mode）

- **知识块 ID**：`WEB-REACT-021`
- **标签**：React、并发模式、时间切片
- **关联题目**：`WEB-BASE-032` 请说明 React 中的 Fiber 架构是什么，解决了什么问题？

### 核心内容

并发模式允许 React 中断渲染，优先处理高优先级更新（如用户输入）。通过 startTransition 标记非紧急更新。Suspense 支持数据获取的等待。目前仍处于实验阶段。

### 常见考点

- React
- 并发模式
- 时间切片
- Fiber
- 可中断渲染

### 优秀回答要点

**WEB-BASE-032 参考回答：**

React Fiber 是对协调算法的重写，将更新过程拆分为小任务（fiber 节点），每个任务可以中断、分片执行，利用浏览器空闲时间。它引入优先级调度，使高优先级更新（如用户输入）能打断低优先级更新（如数据加载），提升响应性。Fiber 采用链表结构，支持暂停、恢复、复用，为并发模式（Concurrent Mode）打下基础。

**学习建议**：在 React 18 中使用 startTransition 优化搜索输入。

---

## React 18 自动批处理（Automatic Batching）

- **知识块 ID**：`WEB-REACT-022`
- **标签**：React、批处理
- **关联题目**：`WEB-BASE-013` React 中 setState 是同步还是异步的？请解释。

### 核心内容

React 18 在 createRoot 下，所有更新（包括 Promise、setTimeout 内）都会自动批处理，减少渲染次数。需注意如果不想批处理，可用 flushSync。

### 常见考点

- React
- 批处理
- setState
- 异步
- 批量更新

### 优秀回答要点

**WEB-BASE-013 参考回答：**

在 React 合成事件和生命周期钩子中，`setState` 是异步的，会进行批量更新，提升性能；在 `setTimeout`、原生事件、Promise 中，`setState` 是同步的（React 17 及之前，React 18 使用 createRoot 后自动批处理）。可通过第二个参数回调获取更新后状态。设计为异步可避免频繁更新，保证内部一致性。

**学习建议**：测试在 React 18 中多次 setState 是否合并渲染。

---

## React Server Components

- **知识块 ID**：`WEB-REACT-023`
- **标签**：React、服务端组件
- **关联题目**：`WEB-SCENE-015` 场景：单页应用如何实现 SEO 优化？

### 核心内容

React Server Components 允许在服务器端渲染组件，零 JS 体积，可访问后端资源，但仍在实验阶段。与 SSR 不同，它保持客户端交互性。

### 常见考点

- React
- 服务端组件
- SEO
- SSR
- 预渲染
- Meta

### 优秀回答要点

**WEB-SCENE-015 参考回答：**

SPA 首屏内容由 JS 生成，爬虫可能抓取不到。解决方案：1. 使用 Nuxt.js/Next.js 服务端渲染，直接返回 HTML；2. 使用预渲染（prerender-spa-plugin）生成静态页面，适合内容变化少的网站；3. 使用 vue-meta 动态管理 meta 标签；4. 配合 sitemap 和百度主动推送。

**学习建议**：了解 RSC 与 SSR 的区别，思考其应用场景。

---
