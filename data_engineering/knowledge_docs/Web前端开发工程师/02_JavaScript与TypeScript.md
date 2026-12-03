# JavaScript 与 TypeScript

> 岗位：Web 前端开发工程师  
> 数据来源：`docs/knowledge_webfront.xlsx` 知识库 + `docs/question_webfront.xlsx` 题库  
> 本文聚合知识块：43 条

---

## var、let、const 区别

- **知识块 ID**：`WEB-JS-001`
- **标签**：JavaScript、var、let、const、作用域
- **关联题目**：`WEB-BASE-003` 简述 JavaScript 中 var、let、const 的区别。

### 核心内容

`var` 有函数作用域，存在变量提升，可重复声明；`let` 和 `const` 有块级作用域，暂时性死区，不可重复声明。`const` 声明基本类型值不可变，引用类型地址不可变但属性可变。推荐优先使用 `const`，必要时用 `let`，避免 `var`。

### 常见考点

- JavaScript
- var
- let
- const
- 作用域

### 优秀回答要点

**WEB-BASE-003 参考回答：**

var 有函数作用域或全局作用域，存在变量提升，可重复声明；let 和 const 有块级作用域，无变量提升（暂时性死区），不可重复声明。const 声明基本类型值不可变，引用类型引用地址不可变，但属性可修改。let 适用于会变动的变量，const 适用于常量或对象引用。

**学习建议**：编写代码验证变量提升和暂时性死区，熟悉块级作用域。

---

## 作用域与作用域链

- **知识块 ID**：`WEB-JS-002`
- **标签**：JavaScript、作用域、作用域链
- **关联题目**：`WEB-BASE-003` 简述 JavaScript 中 var、let、const 的区别。
- **关联题目**：`WEB-BASE-011` 请解释 JavaScript 中的闭包是什么？它有什么实际应用场景？

### 核心内容

作用域决定了变量的可访问范围。JavaScript 采用词法作用域，即函数定义时的作用域决定变量访问。作用域链由当前执行上下文和所有父级上下文的变量对象组成，用于变量查找。理解作用域有助于避免变量冲突和内存泄漏。

### 常见考点

- JavaScript
- 作用域
- 作用域链
- var
- let
- const
- 闭包
- 函数

### 优秀回答要点

**WEB-BASE-003 参考回答：**

var 有函数作用域或全局作用域，存在变量提升，可重复声明；let 和 const 有块级作用域，无变量提升（暂时性死区），不可重复声明。const 声明基本类型值不可变，引用类型引用地址不可变，但属性可修改。let 适用于会变动的变量，const 适用于常量或对象引用。

**WEB-BASE-011 参考回答：**

闭包是指有权访问另一个函数作用域中变量的函数。形成条件：函数嵌套，内部函数引用外部函数的变量，且内部函数被返回或在外部被引用。应用：1. 创建私有变量，例如计数器；2. 防抖节流函数；3. 模块化封装（IIFE 导出对象）。例如：`function makeCounter() { let count = 0; return function() { return ++count; } }`

**学习建议**：分析一段嵌套函数的代码，画出作用域链。

---

## 闭包的定义、原理与应用

- **知识块 ID**：`WEB-JS-003`
- **标签**：JavaScript、闭包、作用域、函数
- **关联题目**：`WEB-BASE-011` 请解释 JavaScript 中的闭包是什么？它有什么实际应用场景？

### 核心内容

闭包是指有权访问另一个函数作用域中变量的函数。形成条件：函数嵌套，内部函数引用外部函数的变量，且内部函数被返回或在外部被引用。闭包可以封装私有变量，实现模块化、防抖节流。但可能导致内存泄漏，需及时解除引用。

### 常见考点

- JavaScript
- 闭包
- 作用域
- 函数

### 优秀回答要点

**WEB-BASE-011 参考回答：**

闭包是指有权访问另一个函数作用域中变量的函数。形成条件：函数嵌套，内部函数引用外部函数的变量，且内部函数被返回或在外部被引用。应用：1. 创建私有变量，例如计数器；2. 防抖节流函数；3. 模块化封装（IIFE 导出对象）。例如：`function makeCounter() { let count = 0; return function() { return ++count; } }`

**学习建议**：实现一个计数器（闭包），并思考如何避免内存泄漏。

---

## this 指向规则

- **知识块 ID**：`WEB-JS-004`
- **标签**：JavaScript、this、作用域、bind、call、apply
- **关联题目**：`WEB-BASE-016` 请说明 JavaScript 中 this 的指向规则，包括默认绑定、隐式绑定、显式绑定、new 绑定。

### 核心内容

this 的指向取决于调用方式：1. 默认绑定（独立函数调用，非严格模式指向 window，严格模式 undefined）；2. 隐式绑定（作为对象方法调用，指向该对象）；3. 显式绑定（call、apply、bind 指定）；4. new 绑定（指向新实例）。优先级：new &gt; 显式 &gt; 隐式 &gt; 默认。箭头函数无自身 this，捕获外层 this。

### 常见考点

- JavaScript
- this
- 作用域
- bind
- call
- apply

### 优秀回答要点

**WEB-BASE-016 参考回答：**

this 指向：1. 默认绑定（独立函数调用，非严格模式指向 window，严格模式 undefined）；2. 隐式绑定（作为对象方法调用，指向该对象）；3. 显式绑定（call、apply、bind 指定）；4. new 绑定（指向新创建的实例）。优先级：new &gt; 显式 &gt; 隐式 &gt; 默认。箭头函数无自己的 this，捕获外层作用域 this。

**学习建议**：用多种方式调用函数，观察 this 变化，并用 bind 固定 this。

---

## 箭头函数与普通函数的区别

- **知识块 ID**：`WEB-JS-005`
- **标签**：JavaScript、箭头函数、this、arguments
- **关联题目**：`WEB-BASE-025` 请说明 ES6 中的箭头函数与普通函数的区别。

### 核心内容

箭头函数没有自己的 this，继承外层函数的 this；不能用作构造函数（不能 new）；没有 arguments 对象，可用 rest 参数替代；没有 prototype 属性；不能用作 Generator 函数。适合用于回调函数、避免 this 绑定问题。

### 常见考点

- JavaScript
- 箭头函数
- this
- arguments

### 优秀回答要点

**WEB-BASE-025 参考回答：**

箭头函数与普通函数区别：1. 箭头函数没有自己的 this，捕获上下文 this（词法作用域），不能用 call/bind 改变；2. 不能作为构造函数（不能 new）；3. 没有 arguments 对象；4. 没有 prototype 属性；5. 不能用作 Generator 函数。适合用于回调函数、避免 this 绑定问题。

**学习建议**：在对象方法中尝试使用箭头函数，分析 this 指向。

---

## 原型与原型链

- **知识块 ID**：`WEB-JS-006`
- **标签**：JavaScript、原型链、prototype、__proto__
- **关联题目**：`WEB-BASE-006` 请描述 JavaScript 的原型链，以及如何实现继承。

### 核心内容

每个函数都有 `prototype` 属性，指向原型对象；每个对象都有 `__proto__` 属性，指向其构造函数的原型。原型链由 `__proto__` 串联形成，当访问对象属性时，沿原型链查找，直到 `null`。原型链是实现继承的基础。

### 常见考点

- JavaScript
- 原型链
- prototype
- __proto__
- 继承

### 优秀回答要点

**WEB-BASE-006 参考回答：**

每个对象都有一个隐式原型 `__proto__` 指向其构造函数的原型对象 `prototype`，原型对象也有自己的原型，最终指向 `null`，形成原型链。实现继承：原型链继承（子构造函数的 prototype 指向父实例）、组合继承（原型链+借用构造函数）、ES6 class 继承（extends）。例如组合继承：`Child.prototype = new Parent()` 并修正 constructor。

**学习建议**：手写一个 instanceof 的实现，加深对原型链的理解。

---

## JavaScript 继承的多种方式

- **知识块 ID**：`WEB-JS-007`
- **标签**：JavaScript、继承、prototype、组合继承
- **关联题目**：`WEB-BASE-006` 请描述 JavaScript 的原型链，以及如何实现继承。

### 核心内容

继承方式：1. 原型链继承（子构造函数 prototype 指向父实例）；2. 借用构造函数（在子构造函数中调用父构造函数）；3. 组合继承（原型链+借用构造函数）；4. 原型式继承（Object.create）；5. 寄生组合式继承（最理想）；6. ES6 class 继承（extends）。每种方式各有优缺点，需理解其原理。

### 常见考点

- JavaScript
- 继承
- prototype
- 组合继承
- 原型链

### 优秀回答要点

**WEB-BASE-006 参考回答：**

每个对象都有一个隐式原型 `__proto__` 指向其构造函数的原型对象 `prototype`，原型对象也有自己的原型，最终指向 `null`，形成原型链。实现继承：原型链继承（子构造函数的 prototype 指向父实例）、组合继承（原型链+借用构造函数）、ES6 class 继承（extends）。例如组合继承：`Child.prototype = new Parent()` 并修正 constructor。

**学习建议**：用 ES5 实现一个寄生组合式继承，并与 ES6 class 对比。

---

## 深拷贝与浅拷贝

- **知识块 ID**：`WEB-JS-008`
- **标签**：JavaScript、深拷贝、浅拷贝、JSON、递归
- **关联题目**：`WEB-BASE-023` 请说明 JavaScript 中深拷贝和浅拷贝的区别，并写出一种深拷贝的实现方式。

### 核心内容

浅拷贝只复制对象第一层属性，嵌套对象仍共享引用（如 `Object.assign`、扩展运算符）。深拷贝递归复制所有层级，得到完全独立对象。JSON 方法（`JSON.parse(JSON.stringify(obj))`）简单但忽略函数、undefined、Symbol，且不能处理循环引用。递归实现需考虑循环引用（使用 WeakMap）。

### 常见考点

- JavaScript
- 深拷贝
- 浅拷贝
- JSON
- 递归

### 优秀回答要点

**WEB-BASE-023 参考回答：**

浅拷贝：只复制对象第一层属性，嵌套对象仍引用同一地址。深拷贝：递归复制所有层级，得到完全独立的对象。JSON 方法：`JSON.parse(JSON.stringify(obj))`，但会忽略函数、undefined、Symbol，且不能处理循环引用。递归实现需判断类型并考虑循环引用（可使用 WeakMap）。

**学习建议**：手写一个深拷贝函数，支持数组、对象、循环引用。

---

## 事件循环（Event Loop）

- **知识块 ID**：`WEB-JS-009`
- **标签**：JavaScript、事件循环、宏任务、微任务、异步
- **关联题目**：`WEB-BASE-019` 解释 JavaScript 的事件循环机制（Event Loop），包括宏任务和微任务。

### 核心内容

JavaScript 单线程通过事件循环处理异步。执行顺序：当前宏任务（整体 script）→ 清空所有微任务 → 取下一个宏任务。宏任务包括 setTimeout、setInterval、I/O、UI 渲染；微任务包括 Promise.then、MutationObserver、queueMicrotask。理解此机制能避免异步执行顺序错误。

### 常见考点

- JavaScript
- 事件循环
- 宏任务
- 微任务
- 异步

### 优秀回答要点

**WEB-BASE-019 参考回答：**

事件循环是 JavaScript 处理异步的机制。执行顺序：先执行当前宏任务（整体 script），执行中遇到微任务就加入微任务队列，遇到宏任务加入宏任务队列。当前宏任务执行完后，立即清空所有微任务。然后从宏任务队列取出下一个宏任务执行，循环。例如：`setTimeout(()=>{},0)` 是宏任务，`Promise.resolve().then()` 是微任务，微任务会先于下一个宏任务执行。

**学习建议**：分析一段包含 setTimeout 和 Promise 的代码，写出执行结果。

---

## Promise 原理与使用

- **知识块 ID**：`WEB-JS-010`
- **标签**：JavaScript、Promise、异步、then、catch
- **关联题目**：`WEB-BASE-019` 解释 JavaScript 的事件循环机制（Event Loop），包括宏任务和微任务。
- **关联题目**：`WEB-SCENE-003` 场景：搜索输入框需要做防抖处理，避免每次输入都请求接口，你如何实现？

### 核心内容

Promise 是异步编程的解决方案，有三种状态：pending、fulfilled、rejected。`then` 方法注册回调，返回新 Promise，支持链式调用。`catch` 捕获错误，`finally` 无论结果都会执行。静态方法 `Promise.all`、`Promise.race`、`Promise.allSettled` 用于并发处理。

### 常见考点

- JavaScript
- Promise
- 异步
- then
- catch
- 事件循环
- 宏任务
- 微任务
- 防抖
- 输入框
- 性能优化

### 优秀回答要点

**WEB-BASE-019 参考回答：**

事件循环是 JavaScript 处理异步的机制。执行顺序：先执行当前宏任务（整体 script），执行中遇到微任务就加入微任务队列，遇到宏任务加入宏任务队列。当前宏任务执行完后，立即清空所有微任务。然后从宏任务队列取出下一个宏任务执行，循环。例如：`setTimeout(()=>{},0)` 是宏任务，`Promise.resolve().then()` 是微任务，微任务会先于下一个宏任务执行。

**WEB-SCENE-003 参考回答：**

防抖函数：`function debounce(fn, delay) { let timer; return function(...args) { clearTimeout(timer); timer = setTimeout(() => fn.apply(this, args), delay); } }`。在搜索框 change 事件中使用 debounce 包装请求函数，延迟 300ms 发送。若输入框清空或组件卸载，需清除定时器。Vue 中可定义在 methods 中用 debounce 包装，或使用 lodash 的 debounce。

**学习建议**：手写一个简单的 Promise，理解其状态流转和链式调用。

---

## async/await 使用

- **知识块 ID**：`WEB-JS-011`
- **标签**：JavaScript、async、await、Promise
- **关联题目**：`WEB-BASE-019` 解释 JavaScript 的事件循环机制（Event Loop），包括宏任务和微任务。
- **关联题目**：`WEB-SCENE-003` 场景：搜索输入框需要做防抖处理，避免每次输入都请求接口，你如何实现？

### 核心内容

`async` 函数返回一个 Promise，内部可以使用 `await` 等待一个 Promise 解决。`await` 只能在 async 函数中使用，它让代码看起来像同步，但实际是异步的。错误处理使用 try/catch。async/await 是基于 Promise 的语法糖，使异步代码更清晰。

### 常见考点

- JavaScript
- async
- await
- Promise
- 事件循环
- 宏任务
- 微任务
- 异步
- 防抖
- 输入框
- 性能优化

### 优秀回答要点

**WEB-BASE-019 参考回答：**

事件循环是 JavaScript 处理异步的机制。执行顺序：先执行当前宏任务（整体 script），执行中遇到微任务就加入微任务队列，遇到宏任务加入宏任务队列。当前宏任务执行完后，立即清空所有微任务。然后从宏任务队列取出下一个宏任务执行，循环。例如：`setTimeout(()=>{},0)` 是宏任务，`Promise.resolve().then()` 是微任务，微任务会先于下一个宏任务执行。

**WEB-SCENE-003 参考回答：**

防抖函数：`function debounce(fn, delay) { let timer; return function(...args) { clearTimeout(timer); timer = setTimeout(() => fn.apply(this, args), delay); } }`。在搜索框 change 事件中使用 debounce 包装请求函数，延迟 300ms 发送。若输入框清空或组件卸载，需清除定时器。Vue 中可定义在 methods 中用 debounce 包装，或使用 lodash 的 debounce。

**学习建议**：将一段 Promise 链式调用改写为 async/await。

---

## 防抖与节流

- **知识块 ID**：`WEB-JS-012`
- **标签**：防抖、节流、性能优化
- **关联题目**：`WEB-BASE-034` 解释 JavaScript 中防抖和节流的区别，并写出简单实现。
- **关联题目**：`WEB-SCENE-003` 场景：搜索输入框需要做防抖处理，避免每次输入都请求接口，你如何实现？
- **关联题目**：`WEB-SCENE-004` 场景：电商商品列表页，需要实现无限滚动加载，你会考虑哪些性能和体验问题？

### 核心内容

防抖（debounce）：触发后等待一定时间，若再次触发则重新计时，适用于输入搜索、窗口 resize。节流（throttle）：单位时间内只执行一次，适用于滚动加载、点击提交。实现方式：防抖用定时器，节流可用时间戳或定时器。注意处理 this 和参数。

### 常见考点

- 防抖
- 节流
- 性能优化
- 输入框
- 无限滚动
- 分页
- 虚拟滚动
- 加载状态

### 优秀回答要点

**WEB-BASE-034 参考回答：**

防抖：触发后等待一定时间，若再次触发则重新计时，适用输入搜索、窗口 resize。节流：单位时间内只执行一次，适用滚动加载、点击提交。简单实现见代码。

**WEB-SCENE-003 参考回答：**

防抖函数：`function debounce(fn, delay) { let timer; return function(...args) { clearTimeout(timer); timer = setTimeout(() => fn.apply(this, args), delay); } }`。在搜索框 change 事件中使用 debounce 包装请求函数，延迟 300ms 发送。若输入框清空或组件卸载，需清除定时器。Vue 中可定义在 methods 中用 debounce 包装，或使用 lodash 的 debounce。

**WEB-SCENE-004 参考回答：**

使用 IntersectionObserver 监听列表底部 sentinel 元素，进入视口时加载下一页。性能上，列表项使用固定高度，配合虚拟滚动（react-window）渲染可见区域，避免 DOM 过多。体验上，显示加载中状态，若加载失败可点击重试；支持保存滚动位置，返回时恢复。

**学习建议**：手写防抖和节流函数，并考虑立即执行选项。

---

## 类型转换与 ==/===

- **知识块 ID**：`WEB-JS-013`
- **标签**：JavaScript、相等运算符、严格相等
- **关联题目**：`WEB-BASE-004` 请说明 == 和 === 的区别，并举例。

### 核心内容

`==` 允许类型转换后比较，转换规则复杂（如 `'1' == 1` 为 true），`null == undefined` 为 true；`===` 要求类型和值都相等，不转换。日常开发推荐使用 `===` 避免隐式转换带来的意外。特殊场景可用 `==` 判断 null/undefined，但更建议显式判断。

### 常见考点

- JavaScript
- 相等运算符
- 严格相等

### 优秀回答要点

**WEB-BASE-004 参考回答：**

== 会在比较前进行类型转换，例如 '1' == 1 为 true；=== 要求类型和值都相等，例如 '1' === 1 为 false。推荐使用 === 避免隐式转换带来的意外。特殊场景如判断 null 或 undefined 时可用 ==（因为 null == undefined 为 true），但更建议显式判断。

**学习建议**：列举几个常见的类型转换陷阱，并用 === 改写。

---

## 垃圾回收与内存泄漏

- **知识块 ID**：`WEB-JS-014`
- **标签**：垃圾回收、内存泄漏、闭包
- **关联题目**：`WEB-BASE-037` 解释浏览器的垃圾回收机制，特别是针对闭包中的内存泄漏。

### 核心内容

浏览器使用标记清除算法，从根对象遍历可达对象。闭包中内部函数引用外部函数的变量，导致这些变量无法被回收，若闭包长期存在则造成内存泄漏。避免方法：闭包使用后赋值为 null，或使用 WeakMap/WeakSet。常见泄漏：全局变量、定时器、DOM 引用、未清理的监听器。

### 常见考点

- 垃圾回收
- 内存泄漏
- 闭包

### 优秀回答要点

**WEB-BASE-037 参考回答：**

浏览器使用标记清除算法，从根对象遍历可达对象。闭包中内部函数引用了外部函数的变量，导致这些变量无法被回收，若闭包长期存在（如全局引用），则造成内存泄漏。解决：闭包使用后赋值为 null，或使用 WeakMap/WeakSet 存储对象，不阻止回收。

**学习建议**：使用 Chrome DevTools 的 Memory 面板检测内存泄漏。

---

## 迭代器与生成器

- **知识块 ID**：`WEB-JS-015`
- **标签**：JavaScript、迭代器、生成器、Symbol.iterator
- **关联题目**：`WEB-BASE-021` 什么是前端工程化？列举你熟悉的前端工程化工具并说明作用。

### 核心内容

迭代器（Iterator）是具有 `next()` 方法的对象，返回 `{value, done}`。可迭代对象实现了 `Symbol.iterator` 方法，如数组、字符串、Map、Set。生成器（Generator）是返回迭代器的函数，通过 `function*` 定义，`yield` 暂停执行。可用于异步流程控制、惰性计算。

### 常见考点

- JavaScript
- 迭代器
- 生成器
- Symbol.iterator
- 前端工程化
- Webpack
- Babel
- ESLint
- 模块化

### 优秀回答要点

**WEB-BASE-021 参考回答：**

前端工程化是指通过工具、规范、流程提升开发效率、代码质量和可维护性。常用工具：Webpack（模块打包、资源处理）、Babel（ES6+ 转译）、ESLint（代码检查）、Prettier（代码格式化）、Husky（Git 钩子）、Jest（单元测试）。它们帮助统一代码风格、自动化构建、处理兼容性等。

**学习建议**：用生成器模拟一个斐波那契数列。

---

## 模块化（CommonJS 与 ES Module）

- **知识块 ID**：`WEB-JS-016`
- **标签**：JavaScript、模块化、CommonJS、ES Module
- **关联题目**：`WEB-BASE-021` 什么是前端工程化？列举你熟悉的前端工程化工具并说明作用。
- **关联题目**：`WEB-PROJECT-009` 你在项目中如何实现按需加载（如图表库、组件库）？

### 核心内容

CommonJS 用于 Node.js，使用 `require` 和 `module.exports`，同步加载。ES Module 是 ES6 标准，使用 `import` 和 `export`，静态分析，支持异步加载。两者语法和机制不同，现代前端开发普遍使用 ES Module，配合打包工具实现按需加载。

### 常见考点

- JavaScript
- 模块化
- CommonJS
- ES Module
- 前端工程化
- Webpack
- Babel
- ESLint
- 按需加载
- babel-plugin-import
- Tree Shaking

### 优秀回答要点

**WEB-BASE-021 参考回答：**

前端工程化是指通过工具、规范、流程提升开发效率、代码质量和可维护性。常用工具：Webpack（模块打包、资源处理）、Babel（ES6+ 转译）、ESLint（代码检查）、Prettier（代码格式化）、Husky（Git 钩子）、Jest（单元测试）。它们帮助统一代码风格、自动化构建、处理兼容性等。

**WEB-PROJECT-009 参考回答：**

项目使用 Element Plus 组件库，通过 babel-plugin-import 插件实现按需加载，避免全量引入。同时配置 Webpack 的 sideEffects: false 以支持 Tree Shaking，移除未使用的代码。对于图表库（ECharts），按需引入需要的模块，减少打包体积。

**学习建议**：对比两种模块化写法，并实践在 webpack 中的配置。

---

## 正则表达式基础

- **知识块 ID**：`WEB-JS-017`
- **标签**：JavaScript、正则表达式、RegExp
- **关联题目**：`WEB-BASE-023` 请说明 JavaScript 中深拷贝和浅拷贝的区别，并写出一种深拷贝的实现方式。

### 核心内容

正则表达式用于字符串匹配、替换。创建方式：字面量 `/pattern/flags` 或 `new RegExp()`。常用方法：`test()`、`exec()`、字符串的 `match()`、`replace()`、`search()`、`split()`。元字符、量词、分组、断言等需要熟练掌握。

### 常见考点

- JavaScript
- 正则表达式
- RegExp
- 深拷贝
- 浅拷贝
- JSON
- 递归

### 优秀回答要点

**WEB-BASE-023 参考回答：**

浅拷贝：只复制对象第一层属性，嵌套对象仍引用同一地址。深拷贝：递归复制所有层级，得到完全独立的对象。JSON 方法：`JSON.parse(JSON.stringify(obj))`，但会忽略函数、undefined、Symbol，且不能处理循环引用。递归实现需判断类型并考虑循环引用（可使用 WeakMap）。

**学习建议**：练习用正则验证邮箱、手机号，提取 URL 参数。

---

## 错误处理与调试

- **知识块 ID**：`WEB-JS-018`
- **标签**：JavaScript、错误处理、try-catch、window.onerror
- **关联题目**：`WEB-PROJECT-008` 你在项目中如何处理前端日志和错误监控？
- **关联题目**：`WEB-SCENE-020` 场景：需要实现一个前端错误监控 SDK，捕获 JS 错误、资源加载错误、Promise 未处理异常，并上报，你会如何设计？

### 核心内容

`try-catch` 捕获同步代码异常；`window.onerror` 捕获全局 JS 错误；`window.addEventListener('unhandledrejection')` 捕获未处理的 Promise 错误。资源加载错误可通过 `addEventListener('error')` 捕获。生产环境可上报错误到监控平台（如 Sentry）。

### 常见考点

- JavaScript
- 错误处理
- try-catch
- window.onerror
- 日志
- 监控
- Sentry
- 埋点
- 错误监控
- SDK

### 优秀回答要点

**WEB-PROJECT-008 参考回答：**

项目接入 Sentry 进行错误监控，通过 Vue.config.errorHandler 捕获 Vue 错误，window.onerror 捕获 JS 错误，window.addEventListener 捕获资源加载错误。同时封装日志上报函数，关键操作埋点。为避免过多上报，设置采样率和错误去重（根据错误堆栈）。

**WEB-SCENE-020 参考回答：**

SDK 初始化时：window.onerror 记录错误信息（message、url、行号）；window.addEventListener('error') 捕获资源加载错误（如图片、script）；window.addEventListener('unhandledrejection') 捕获 Promise 错误。将错误信息封装为统一格式，存入队列，定时或使用 sendBeacon 上报。设置采样率避免过多。

**学习建议**：封装一个简单的错误监控函数，包含错误堆栈。

---

## 事件委托

- **知识块 ID**：`WEB-JS-019`
- **标签**：JavaScript、事件委托、事件冒泡、性能
- **关联题目**：`WEB-BASE-009` 什么是事件委托？它有什么优点？请用 JavaScript 实现一个简单的事件委托。

### 核心内容

事件委托基于事件冒泡，将事件监听绑定到父元素上，通过 `e.target` 判断实际触发元素。优点：减少内存占用，动态添加的元素自动绑定。适用于列表项点击、表单验证等。注意：不是所有事件都冒泡（如 focus、blur），但可通过捕获阶段处理。

### 常见考点

- JavaScript
- 事件委托
- 事件冒泡
- 性能

### 优秀回答要点

**WEB-BASE-009 参考回答：**

事件委托基于事件冒泡，将事件监听绑定到父元素，利用 `e.target` 判断实际触发元素。优点：减少监听器数量，提升性能；动态添加的子元素也能自动响应事件。实现：`ul.addEventListener('click', function(e) { if(e.target.tagName === 'LI') { console.log(e.target.innerText); } });`

**学习建议**：实现一个动态列表，点击 li 弹出内容，用事件委托完成。

---

## 常用数组方法详解

- **知识块 ID**：`WEB-JS-020`
- **标签**：JavaScript、数组、map、filter、reduce
- **关联题目**：`WEB-BASE-023` 请说明 JavaScript 中深拷贝和浅拷贝的区别，并写出一种深拷贝的实现方式。
- **关联题目**：`WEB-BASE-034` 解释 JavaScript 中防抖和节流的区别，并写出简单实现。

### 核心内容

数组方法：`map` 映射新数组，`filter` 过滤，`reduce` 累积，`forEach` 遍历，`some/every` 判断，`find/findIndex` 查找元素，`sort` 排序（注意数字排序需传比较函数）。这些方法不改变原数组（除 `sort`、`splice` 等）。掌握它们能写出更简洁的函数式代码。

### 常见考点

- JavaScript
- 数组
- map
- filter
- reduce
- 深拷贝
- 浅拷贝
- JSON
- 递归
- 防抖
- 节流
- 性能优化

### 优秀回答要点

**WEB-BASE-023 参考回答：**

浅拷贝：只复制对象第一层属性，嵌套对象仍引用同一地址。深拷贝：递归复制所有层级，得到完全独立的对象。JSON 方法：`JSON.parse(JSON.stringify(obj))`，但会忽略函数、undefined、Symbol，且不能处理循环引用。递归实现需判断类型并考虑循环引用（可使用 WeakMap）。

**WEB-BASE-034 参考回答：**

防抖：触发后等待一定时间，若再次触发则重新计时，适用输入搜索、窗口 resize。节流：单位时间内只执行一次，适用滚动加载、点击提交。简单实现见代码。

**学习建议**：用 reduce 实现 map 和 filter，加深理解。

---

## 对象常用方法

- **知识块 ID**：`WEB-JS-021`
- **标签**：JavaScript、对象、Object.assign、keys、values
- **关联题目**：`WEB-BASE-023` 请说明 JavaScript 中深拷贝和浅拷贝的区别，并写出一种深拷贝的实现方式。

### 核心内容

`Object.assign` 用于合并对象（浅拷贝），`Object.keys/values/entries` 遍历属性，`Object.create` 创建对象（指定原型），`Object.defineProperty` 定义属性描述符，`Object.freeze/seal` 控制对象可变性。理解属性描述符有助于深入理解 Vue 2 响应式原理。

### 常见考点

- JavaScript
- 对象
- Object.assign
- keys
- values
- 深拷贝
- 浅拷贝
- JSON
- 递归

### 优秀回答要点

**WEB-BASE-023 参考回答：**

浅拷贝：只复制对象第一层属性，嵌套对象仍引用同一地址。深拷贝：递归复制所有层级，得到完全独立的对象。JSON 方法：`JSON.parse(JSON.stringify(obj))`，但会忽略函数、undefined、Symbol，且不能处理循环引用。递归实现需判断类型并考虑循环引用（可使用 WeakMap）。

**学习建议**：使用 Object.defineProperty 实现一个简单的响应式。

---

## 函数柯里化

- **知识块 ID**：`WEB-JS-022`
- **标签**：JavaScript、柯里化、高阶函数
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

柯里化（Currying）是把接受多个参数的函数变换成接受单一参数的函数，并返回接受余下参数的新函数。常用于参数复用、延迟执行。可通过 `bind` 或递归实现。在 React 中常用来绑定事件处理函数传递额外参数。

### 常见考点

- JavaScript
- 柯里化
- 高阶函数
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：手写一个通用的柯里化函数。

---

## 设计模式（单例、观察者）

- **知识块 ID**：`WEB-JS-023`
- **标签**：JavaScript、设计模式、单例、观察者
- **关联题目**：`WEB-BASE-011` 请解释 JavaScript 中的闭包是什么？它有什么实际应用场景？
- **关联题目**：`WEB-PROJECT-001` 在你的前端项目中，你是如何管理全局状态（如用户信息、主题）的？

### 核心内容

单例模式确保一个类只有一个实例，如 Vuex 的 store。观察者模式（发布-订阅）定义对象间一对多依赖，当一个对象状态改变，所有依赖者自动更新，如事件总线（EventBus）。在 JavaScript 中常用 `EventTarget` 或自定义实现。

### 常见考点

- JavaScript
- 设计模式
- 单例
- 观察者
- 闭包
- 作用域
- 函数
- 状态管理
- Vuex
- Redux
- 全局变量

### 优秀回答要点

**WEB-BASE-011 参考回答：**

闭包是指有权访问另一个函数作用域中变量的函数。形成条件：函数嵌套，内部函数引用外部函数的变量，且内部函数被返回或在外部被引用。应用：1. 创建私有变量，例如计数器；2. 防抖节流函数；3. 模块化封装（IIFE 导出对象）。例如：`function makeCounter() { let count = 0; return function() { return ++count; } }`

**WEB-PROJECT-001 参考回答：**

在项目中，我使用 Vuex（或 Pinia）管理全局状态。将状态按模块拆分（如 user、settings、cart），通过 mutations 同步修改，actions 处理异步逻辑（如登录请求）。使用插件如 vuex-persistedstate 将用户 token 和主题保存到 localStorage，实现页面刷新后状态恢复。

**学习建议**：实现一个简单的发布-订阅类，用于跨组件通信。

---

## TypeScript 基础类型

- **知识块 ID**：`WEB-TS-001`
- **标签**：TypeScript、类型、基础
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

TypeScript 是 JavaScript 的超集，添加了静态类型。基础类型：boolean、number、string、array（`number[]` 或 `Array<number>`）、tuple（元组）、enum（枚举）、any、unknown、void、null、undefined、never。类型注解帮助开发者捕获错误。

### 常见考点

- TypeScript
- 类型
- 基础
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：将一段 JavaScript 代码重写为 TypeScript，并添加类型。

---

## 接口（interface）与类型别名（type）

- **知识块 ID**：`WEB-TS-002`
- **标签**：TypeScript、interface、type
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

`interface` 和 `type` 都可以描述对象类型。`interface` 支持声明合并，可被类实现（`implements`），通常用于定义 API 或对象结构。`type` 更灵活，可定义联合类型、交叉类型、元组、基本类型别名。建议优先使用 `interface`，需要复杂类型时用 `type`。

### 常见考点

- TypeScript
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：用 interface 定义一个 Props 类型，用 type 定义一个联合类型。

---

## TypeScript 类与继承

- **知识块 ID**：`WEB-TS-003`
- **标签**：TypeScript、类、继承、public、private
- **关联题目**：`WEB-BASE-006` 请描述 JavaScript 的原型链，以及如何实现继承。
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

TypeScript 扩展了类的语法，添加可见性修饰符：`public`（默认）、`private`、`protected`。支持抽象类（`abstract`）、只读属性（`readonly`）、静态属性（`static`）。实现接口用 `implements`。类型系统在编译时检查，不影响运行时。

### 常见考点

- TypeScript
- 类
- 继承
- public
- private
- JavaScript
- 原型链
- prototype
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-006 参考回答：**

每个对象都有一个隐式原型 `__proto__` 指向其构造函数的原型对象 `prototype`，原型对象也有自己的原型，最终指向 `null`，形成原型链。实现继承：原型链继承（子构造函数的 prototype 指向父实例）、组合继承（原型链+借用构造函数）、ES6 class 继承（extends）。例如组合继承：`Child.prototype = new Parent()` 并修正 constructor。

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：用 TypeScript 编写一个继承示例，演示 public/private 的区别。

---

## 泛型

- **知识块 ID**：`WEB-TS-004`
- **标签**：TypeScript、泛型
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

泛型（Generic）允许在定义函数、接口、类时不指定具体类型，使用时再指定，增加代码复用性。如 `function identity<T>(arg: T): T { return arg; }`。常用泛型约束（`extends`）限制类型范围。

### 常见考点

- TypeScript
- 泛型
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：实现一个泛型函数，接收一个数组并返回其第一个元素。

---

## 类型推断与类型断言

- **知识块 ID**：`WEB-TS-005`
- **标签**：TypeScript、类型推断、类型断言
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

TypeScript 会根据赋值自动推断类型。类型断言（`as` 或 `<Type>`）用于告诉编译器某个值的具体类型，但不会进行类型转换。如 `const input = document.getElementById('myInput') as HTMLInputElement;`。断言需谨慎，可能掩盖运行时错误。

### 常见考点

- TypeScript
- 类型推断
- 类型断言
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：在获取 DOM 元素时使用类型断言，并验证类型正确性。

---

## 声明文件

- **知识块 ID**：`WEB-TS-006`
- **标签**：TypeScript、声明文件、.d.ts
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

声明文件（`.d.ts`）用于描述 JavaScript 库的类型信息，使 TypeScript 能进行类型检查。`declare` 关键字定义类型。对于第三方库，通常通过 `@types/xxx` 安装。自己写声明文件可让非 TS 代码也能获得类型提示。

### 常见考点

- TypeScript
- 声明文件
- .d.ts
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：为某个无类型声明的 npm 包编写一个简单的 `.d.ts` 文件。

---

## Proxy 与 Reflect 详解

- **知识块 ID**：`WEB-JS-024`
- **标签**：JavaScript、Proxy、Reflect
- **关联题目**：`WEB-BASE-012` 什么是 Vue 中的响应式原理？请简要描述其实现方式。
- **关联题目**：`WEB-BASE-023` 请说明 JavaScript 中深拷贝和浅拷贝的区别，并写出一种深拷贝的实现方式。

### 核心内容

Proxy 用于定义对象基本操作的拦截（如 get、set），可实现响应式、数据校验。Reflect 提供与代理拦截方法对应的默认行为，常用于在拦截器中调用。

### 常见考点

- JavaScript
- Proxy
- Reflect
- Vue
- 响应式原理
- Object.defineProperty
- 深拷贝
- 浅拷贝
- JSON
- 递归

### 优秀回答要点

**WEB-BASE-012 参考回答：**

Vue 2 响应式通过 `Object.defineProperty` 递归劫持 data 对象的属性，为每个属性创建 Dep 收集依赖（Watcher），属性变化时通知 Watcher 更新视图。对数组，重写了 7 个变异方法。Vue 3 使用 `Proxy` 代理整个对象，可直接监听新增属性和数组索引/长度变化，性能更好。

**WEB-BASE-023 参考回答：**

浅拷贝：只复制对象第一层属性，嵌套对象仍引用同一地址。深拷贝：递归复制所有层级，得到完全独立的对象。JSON 方法：`JSON.parse(JSON.stringify(obj))`，但会忽略函数、undefined、Symbol，且不能处理循环引用。递归实现需判断类型并考虑循环引用（可使用 WeakMap）。

**学习建议**：用 Proxy 实现一个简单的响应式对象，监听属性变化。

---

## 迭代器（Iterator）与可迭代协议

- **知识块 ID**：`WEB-JS-025`
- **标签**：JavaScript、迭代器、Symbol.iterator
- **关联题目**：`WEB-BASE-021` 什么是前端工程化？列举你熟悉的前端工程化工具并说明作用。

### 核心内容

可迭代对象必须实现 Symbol.iterator 方法，返回一个迭代器。迭代器具有 next() 方法，返回 { value, done }。内置对象（数组、字符串、Map、Set）都是可迭代的。

### 常见考点

- JavaScript
- 迭代器
- Symbol.iterator
- 前端工程化
- Webpack
- Babel
- ESLint
- 模块化

### 优秀回答要点

**WEB-BASE-021 参考回答：**

前端工程化是指通过工具、规范、流程提升开发效率、代码质量和可维护性。常用工具：Webpack（模块打包、资源处理）、Babel（ES6+ 转译）、ESLint（代码检查）、Prettier（代码格式化）、Husky（Git 钩子）、Jest（单元测试）。它们帮助统一代码风格、自动化构建、处理兼容性等。

**学习建议**：为自定义类实现 Symbol.iterator，使其可用 for...of 遍历。

---

## 生成器（Generator）高级应用

- **知识块 ID**：`WEB-JS-026`
- **标签**：JavaScript、生成器
- **关联题目**：`WEB-BASE-021` 什么是前端工程化？列举你熟悉的前端工程化工具并说明作用。

### 核心内容

生成器函数 function* 返回一个 Generator 对象，支持 yield 暂停和 next() 恢复。可用于异步流程控制（配合 co 库）、无限序列生成、状态机等。

### 常见考点

- JavaScript
- 生成器
- 前端工程化
- Webpack
- Babel
- ESLint
- 模块化

### 优秀回答要点

**WEB-BASE-021 参考回答：**

前端工程化是指通过工具、规范、流程提升开发效率、代码质量和可维护性。常用工具：Webpack（模块打包、资源处理）、Babel（ES6+ 转译）、ESLint（代码检查）、Prettier（代码格式化）、Husky（Git 钩子）、Jest（单元测试）。它们帮助统一代码风格、自动化构建、处理兼容性等。

**学习建议**：用生成器模拟一个斐波那契数列生成器，实现惰性求值。

---

## 装饰器（Decorator）提案与使用

- **知识块 ID**：`WEB-JS-027`
- **标签**：JavaScript、装饰器
- **关联题目**：`WEB-BASE-036` 请解释 React 中的高阶组件（HOC）和 render props，它们解决了什么问题？

### 核心内容

装饰器是 Stage 3 提案，用于修改类或方法的行为。常用在框架中（如 MobX、Angular）。语法 @decorator，可接收目标、属性名、描述符。目前需 Babel 或 TypeScript 编译。

### 常见考点

- JavaScript
- 装饰器
- HOC
- render props
- 逻辑复用

### 优秀回答要点

**WEB-BASE-036 参考回答：**

高阶组件（HOC）和 render props 都是 React 中复用组件逻辑的模式。HOC 如 withRouter，可横切关注点；render props 如 &lt;Mouse&gt; {mouse =&gt; ...} &lt;/Mouse&gt;，更灵活但可能嵌套过深。Hooks 后来提供了更简洁的复用方式。

**学习建议**：用装饰器实现一个日志记录功能，自动打印方法调用。

---

## 异步迭代（Async Iterator）

- **知识块 ID**：`WEB-JS-028`
- **标签**：JavaScript、异步迭代、for-await-of
- **关联题目**：`WEB-BASE-019` 解释 JavaScript 的事件循环机制（Event Loop），包括宏任务和微任务。

### 核心内容

异步迭代器用于异步数据源（如分页 API、流）。通过 Symbol.asyncIterator 实现，可用 for await...of 循环。生成器可用 async function* 定义。

### 常见考点

- JavaScript
- 异步迭代
- for-await-of
- 事件循环
- 宏任务
- 微任务
- 异步

### 优秀回答要点

**WEB-BASE-019 参考回答：**

事件循环是 JavaScript 处理异步的机制。执行顺序：先执行当前宏任务（整体 script），执行中遇到微任务就加入微任务队列，遇到宏任务加入宏任务队列。当前宏任务执行完后，立即清空所有微任务。然后从宏任务队列取出下一个宏任务执行，循环。例如：`setTimeout(()=>{},0)` 是宏任务，`Promise.resolve().then()` 是微任务，微任务会先于下一个宏任务执行。

**学习建议**：实现一个异步迭代器，每隔一秒返回一个数字。

---

## 事件循环中的微任务队列详解

- **知识块 ID**：`WEB-JS-029`
- **标签**：JavaScript、事件循环、微任务
- **关联题目**：`WEB-BASE-019` 解释 JavaScript 的事件循环机制（Event Loop），包括宏任务和微任务。

### 核心内容

微任务包括 Promise.then、MutationObserver、queueMicrotask。每个宏任务后清空微任务队列。微任务中产生的微任务也会在当前清空中执行，直到队列为空。

### 常见考点

- JavaScript
- 事件循环
- 微任务
- 宏任务
- 异步

### 优秀回答要点

**WEB-BASE-019 参考回答：**

事件循环是 JavaScript 处理异步的机制。执行顺序：先执行当前宏任务（整体 script），执行中遇到微任务就加入微任务队列，遇到宏任务加入宏任务队列。当前宏任务执行完后，立即清空所有微任务。然后从宏任务队列取出下一个宏任务执行，循环。例如：`setTimeout(()=>{},0)` 是宏任务，`Promise.resolve().then()` 是微任务，微任务会先于下一个宏任务执行。

**学习建议**：分析一段嵌套 Promise 的代码，写出执行顺序。

---

## 手写 Promise.all 与 Promise.race

- **知识块 ID**：`WEB-JS-030`
- **标签**：JavaScript、Promise、实现
- **关联题目**：`WEB-BASE-019` 解释 JavaScript 的事件循环机制（Event Loop），包括宏任务和微任务。

### 核心内容

Promise.all 接收可迭代对象，所有成功则返回结果数组，任一失败则立即 reject。Promise.race 返回第一个 settled 的结果。手写可加深对 Promise 的理解。

### 常见考点

- JavaScript
- Promise
- 实现
- 事件循环
- 宏任务
- 微任务
- 异步

### 优秀回答要点

**WEB-BASE-019 参考回答：**

事件循环是 JavaScript 处理异步的机制。执行顺序：先执行当前宏任务（整体 script），执行中遇到微任务就加入微任务队列，遇到宏任务加入宏任务队列。当前宏任务执行完后，立即清空所有微任务。然后从宏任务队列取出下一个宏任务执行，循环。例如：`setTimeout(()=>{},0)` 是宏任务，`Promise.resolve().then()` 是微任务，微任务会先于下一个宏任务执行。

**学习建议**：手写 Promise.all，考虑空数组和异常处理。

---

## 函数记忆（Memoization）

- **知识块 ID**：`WEB-JS-031`
- **标签**：JavaScript、记忆化、性能优化
- **关联题目**：`WEB-BASE-034` 解释 JavaScript 中防抖和节流的区别，并写出简单实现。

### 核心内容

函数记忆是缓存函数计算结果，避免重复计算。常用于纯函数、递归（如斐波那契）。可用闭包实现缓存对象。

### 常见考点

- JavaScript
- 记忆化
- 性能优化
- 防抖
- 节流

### 优秀回答要点

**WEB-BASE-034 参考回答：**

防抖：触发后等待一定时间，若再次触发则重新计时，适用输入搜索、窗口 resize。节流：单位时间内只执行一次，适用滚动加载、点击提交。简单实现见代码。

**学习建议**：为斐波那契函数添加记忆化，对比性能提升。

---

## 位运算符在前端的妙用

- **知识块 ID**：`WEB-JS-032`
- **标签**：JavaScript、位运算
- **关联题目**：`WEB-BASE-004` 请说明 == 和 === 的区别，并举例。

### 核心内容

位运算（&amp;、

### 常见考点

- JavaScript
- 位运算
- 相等运算符
- 严格相等

### 优秀回答要点

**WEB-BASE-004 参考回答：**

== 会在比较前进行类型转换，例如 '1' == 1 为 true；=== 要求类型和值都相等，例如 '1' === 1 为 false。推荐使用 === 避免隐式转换带来的意外。特殊场景如判断 null 或 undefined 时可用 ==（因为 null == undefined 为 true），但更建议显式判断。

**学习建议**：、~、^、&lt;&lt;、&gt;&gt;）可用于权限组合、状态标志、颜色值提取等，性能优于算术运算。例如用 flags &amp; FLAG_A 检查权限。

---

## 使用 IntersectionObserver 实现曝光埋点

- **知识块 ID**：`WEB-JS-033`
- **标签**：IntersectionObserver、埋点、性能优化
- **关联题目**：`WEB-PROJECT-016` 你在项目中如何实现埋点统计，包括页面访问和用户行为？
- **关联题目**：`WEB-SCENE-001` 场景：实现一个图片懒加载指令，当图片进入视口时加载真实图片，你如何设计？

### 核心内容

IntersectionObserver 可监听元素进入视口，用于曝光埋点，避免滚动事件计算性能问题。可配置阈值、根边距。

### 常见考点

- IntersectionObserver
- 埋点
- 性能优化
- 统计
- PV
- UV
- 事件
- 懒加载
- 指令

### 优秀回答要点

**WEB-PROJECT-016 参考回答：**

项目使用自定义埋点工具，通过路由守卫监听页面切换，自动发送 PV。对用户行为（如按钮点击），封装指令 v-stat，传入事件名称，触发时上报。上报采用 navigator.sendBeacon 或图片请求，确保页面卸载时也能发送。数据先存储到队列，定时上报或批量发送，减少请求量。

**WEB-SCENE-001 参考回答：**

设计一个 Vue 自定义指令 `v-lazy`。在 mounted 中创建 IntersectionObserver，观察图片元素，当可见时，将 data-src 赋给 src，并停止观察。如果浏览器不支持，降级为监听 scroll 事件（加节流）计算位置。同时处理加载失败时显示占位图，组件销毁时断开 observer。

**学习建议**：实现一个指令，当图片进入视口时上报曝光事件。

---

## 使用 ResizeObserver 监听元素尺寸变化

- **知识块 ID**：`WEB-JS-034`
- **标签**：ResizeObserver、响应式
- **关联题目**：`WEB-SCENE-007` 场景：前端需要展示大量实时数据（如股票列表），每秒更新，如何保证性能不卡顿？

### 核心内容

ResizeObserver 可监听元素内容盒、边框盒尺寸变化，常用于自适应组件、图表重绘。与 window.resize 相比，更精准。

### 常见考点

- ResizeObserver
- 响应式
- 实时数据
- 虚拟列表
- requestAnimationFrame
- Web Worker

### 优秀回答要点

**WEB-SCENE-007 参考回答：**

采用虚拟列表（如 react-virtualized），只渲染可视区行。数据变化时，使用不可变数据（Immer）比较，只更新变化行的样式。对于频繁的推送，使用 requestAnimationFrame 批量更新，避免每毫秒更新。复杂的计算（如数据处理）放在 Web Worker 中，主线程只负责渲染。

**学习建议**：实现一个组件，当父容器宽度变化时重新计算内部布局。

---

## 条件类型（Conditional Types）

- **知识块 ID**：`WEB-TS-007`
- **标签**：TypeScript、条件类型
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

条件类型根据类型关系选择类型，如 T extends U ? X : Y。常用于类型工具（如 Exclude、Extract）。可结合 infer 提取类型。

### 常见考点

- TypeScript
- 条件类型
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：实现一个 Flatten 类型，将数组类型展平为元素类型。

---

## 映射类型（Mapped Types）

- **知识块 ID**：`WEB-TS-008`
- **标签**：TypeScript、映射类型
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

映射类型通过 in keyof 遍历对象键生成新类型，如 Readonly&lt;T&gt;、Partial&lt;T&gt;。keyof 与索引访问结合使用。

### 常见考点

- TypeScript
- 映射类型
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：实现一个 Nullable 类型，将对象所有属性改为 T \

---

## 模板字面量类型（Template Literal Types）

- **知识块 ID**：`WEB-TS-009`
- **标签**：TypeScript、模板字面量
- **关联题目**：`WEB-BASE-039` 解释 TypeScript 中的 interface 和 type 的区别，以及什么时候使用。

### 核心内容

模板字面量类型基于字符串字面量拼接类型，如 `${K}-${V}`。常用于生成事件名称、CSS 类名等。

### 常见考点

- TypeScript
- 模板字面量
- interface
- type
- 类型别名

### 优秀回答要点

**WEB-BASE-039 参考回答：**

interface 和 type 在 TS 中都可以描述对象类型。interface 更面向对象，支持声明合并，可被类实现（implements）。type 更灵活，可定义联合类型、交叉类型、工具类型等。建议优先使用 interface 定义对象/API，当需要复杂类型操作时用 type。

**学习建议**：定义一个类型，将对象键转换为 onClick 形式。

---
