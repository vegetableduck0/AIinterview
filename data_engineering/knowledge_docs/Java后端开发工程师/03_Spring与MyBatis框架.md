# Spring 与 MyBatis 框架

> 岗位：Java 后端开发工程师  
> 数据来源：`docs/knowledge_javaback.xlsx` 知识库 + `docs/question_javaback.xlsx` 题库  
> 本文聚合知识块：16 条

---

## Spring中IOC概念详解

- **知识块 ID**：`JAVA-SPRING-001`
- **标签**：Spring、IOC、控制反转、容器
- **关联题目**：`JAVA-BASE-014` 简述 Spring 中 IOC 和 DI 的概念及关系

### 核心内容

IOC（Inversion of Control）即控制反转，是一种设计思想，将对象的创建、管理权从程序员手中反转到Spring容器。容器负责对象的生命周期和依赖关系，程序员只需通过配置或注解声明依赖。IOC降低了代码耦合，提高了可测试性和可扩展性。

### 常见考点

- Spring
- IOC
- 控制反转
- 容器
- DI
- 依赖注入

### 优秀回答要点

**JAVA-BASE-014 参考回答：**

IOC（控制反转）和 DI（依赖注入）是 Spring 的核心思想，二者本质是同一概念的不同表述：1. IOC（控制反转）：将对象的创建、管理权从开发者代码反转到 Spring 容器，开发者无需手动 new 对象，由容器统一控制，降低代码耦合；2. DI（依赖注入）：是IOC 的具体实现方式，容器在创建对象时，自动将对象依赖的其他对象注入到当前对象中（如构造器注入、setter 注入、注解注入）；关系：DI 是实现 IOC 思想的核心手段，IOC 是 DI 要达成的最终目标。

**学习建议**：理解IOC与传统方式的不同，掌握Spring IOC容器的基本使用。

---

## Spring中DI（依赖注入）详解

- **知识块 ID**：`JAVA-SPRING-002`
- **标签**：Spring、DI、依赖注入、注入方式
- **关联题目**：`JAVA-BASE-014` 简述 Spring 中 IOC 和 DI 的概念及关系

### 核心内容

DI（Dependency Injection）是IOC的具体实现，指容器在创建对象时自动将其依赖的对象注入。Spring支持三种注入方式：构造器注入、setter注入、字段注入（@Autowired）。推荐使用构造器注入，保证依赖不可变且易于测试。DI通过反射实现，降低了组件间的耦合。

### 常见考点

- Spring
- DI
- 依赖注入
- 注入方式
- IOC
- 控制反转
- 容器

### 优秀回答要点

**JAVA-BASE-014 参考回答：**

IOC（控制反转）和 DI（依赖注入）是 Spring 的核心思想，二者本质是同一概念的不同表述：1. IOC（控制反转）：将对象的创建、管理权从开发者代码反转到 Spring 容器，开发者无需手动 new 对象，由容器统一控制，降低代码耦合；2. DI（依赖注入）：是IOC 的具体实现方式，容器在创建对象时，自动将对象依赖的其他对象注入到当前对象中（如构造器注入、setter 注入、注解注入）；关系：DI 是实现 IOC 思想的核心手段，IOC 是 DI 要达成的最终目标。

**学习建议**：掌握不同注入方式的优缺点，学会使用@Autowired和@Resource。

---

## IOC与DI的关系

- **知识块 ID**：`JAVA-SPRING-003`
- **标签**：Spring、IOC、DI、关系
- **关联题目**：`JAVA-BASE-014` 简述 Spring 中 IOC 和 DI 的概念及关系

### 核心内容

IOC是一种设计思想，DI是IOC的具体实现方式。可以说IOC是目标，DI是手段。Spring通过DI实现IOC，将对象依赖交由容器管理，从而实现了控制反转。两者本质是同一概念的不同表述。

### 常见考点

- Spring
- IOC
- DI
- 关系
- 控制反转
- 依赖注入
- 容器

### 优秀回答要点

**JAVA-BASE-014 参考回答：**

IOC（控制反转）和 DI（依赖注入）是 Spring 的核心思想，二者本质是同一概念的不同表述：1. IOC（控制反转）：将对象的创建、管理权从开发者代码反转到 Spring 容器，开发者无需手动 new 对象，由容器统一控制，降低代码耦合；2. DI（依赖注入）：是IOC 的具体实现方式，容器在创建对象时，自动将对象依赖的其他对象注入到当前对象中（如构造器注入、setter 注入、注解注入）；关系：DI 是实现 IOC 思想的核心手段，IOC 是 DI 要达成的最终目标。

**学习建议**：理解两者的辩证关系，不要混淆。

---

## @RestController与@Controller的区别

- **知识块 ID**：`JAVA-SPRING-004`
- **标签**：SpringBoot、@RestController、@Controller、@ResponseBody
- **关联题目**：`JAVA-BASE-015` SpringBoot 中 @RestController 和 @Controller 的区别

### 核心内容

@Controller是Spring MVC的传统控制器注解，用于处理HTTP请求，默认返回视图名称。@RestController是Spring4引入的组合注解，相当于@Controller + @ResponseBody，所有方法默认返回JSON/XML数据，适用于前后端分离项目。@ResponseBody可将返回值直接写入HTTP响应体。

### 常见考点

- SpringBoot
- @RestController
- @Controller
- @ResponseBody
- 注解
- 返回值

### 优秀回答要点

**JAVA-BASE-015 参考回答：**

两者均为 SpringBoot 中标识控制器的注解，核心区别在于返回值处理方式：1. @Controller：传统 MVC 注解，返回值默认是页面视图名（如 jsp/html），需配合@ResponseBody注解才能将返回值转为 JSON 格式；2. @RestController：Spring4 + 推出的组合注解，=@Controller + @ResponseBody，默认将所有方法返回值转为 JSON/XML 格式，无需额外加注解；适用场景：@Controller 适用于传统前后端不分离项目；@RestController 适用于前后端分离项目（返回接口数据）。

**学习建议**：掌握两者的使用场景，理解@ResponseBody的作用。

---

## MyBatis中#{}和${}的区别

- **知识块 ID**：`JAVA-MYBATIS-001`
- **标签**：MyBatis、#{}、${}、SQL注入、预编译
- **关联题目**：`JAVA-BASE-020` MyBatis 中 #{} 和 ${} 的核心区别是什么

### 核心内容

MyBatis中，#{}是预编译处理，将参数替换为占位符?，并设置参数值，能防止SQL注入；${}是字符串直接拼接，将参数值拼接到SQL中，无法防止SQL注入，存在安全风险。#{}会自动为字符串加引号，${}不会。${}仅适用于动态表名、字段名等必须直接拼接的场景，且需严格校验参数。

### 常见考点

- MyBatis
- #{}
- ${}
- SQL注入
- 预编译
- 参数拼接
- SQL 注入

### 优秀回答要点

**JAVA-BASE-020 参考回答：**

#{} 和是中接收参数的核心方式，核心区别在于参数拼接方式和注入防护：：预编译处理，将参数作为占位符？处理，自动为参数加引号，能有效防止注入，是默认推荐的方式；{}：字符串直接拼接，将参数直接拼接到 SQL 语句中，不加引号，无法防止 SQL 注入，存在安全风险；适用场景：#{} 适用于大部分参数传递场景（如查询条件、插入值）；${} 仅适用于动态拼接表名、字段名 ** 等必须直接拼接的场景（需做严格的参数校验）。

**学习建议**：默认使用#{}，了解${}的风险和适用场景。

---

## SpringBoot自动配置原理

- **知识块 ID**：`JAVA-SPRING-005`
- **标签**：SpringBoot、自动配置、@EnableAutoConfiguration、条件注解、starter
- **关联题目**：`JAVA-BASE-022` SpringBoot 自动配置的核心原理是什么

### 核心内容

SpringBoot自动配置基于@EnableAutoConfiguration，它通过@Import导入AutoConfigurationImportSelector，扫描META-INF/spring.factories中的自动配置类，并根据条件注解（如@ConditionalOnClass、@ConditionalOnMissingBean）判断是否生效。自动配置类会创建默认Bean，用户可通过自定义Bean覆盖。Starter依赖引入后，自动配置即可生效。

### 常见考点

- SpringBoot
- 自动配置
- @EnableAutoConfiguration
- 条件注解
- starter

### 优秀回答要点

**JAVA-BASE-022 参考回答：**

SpringBoot 自动配置的核心是通过注解 + 配置文件，实现根据依赖自动加载配置类，无需开发者手动编写 XML/Java 配置，核心原理：1. 核心注解：@SpringBootApplication 包含 **@EnableAutoConfiguration**，是自动配置的入口；2. 配置加载：@EnableAutoConfiguration 通过 @Import 导入 AutoConfigurationImportSelector，该类会扫描META-INF/spring/factories文件，加载其中的自动配置类（如 DataSourceAutoConfiguration、RedisAutoConfiguration）；3. 条件过滤：自动配置类上添加 **@Conditional 系列注解 **（如 @ConditionalOnClass、@ConditionalOnMissingBean），仅当满足条件时（如存在对应依赖包、无自定义 Bean），才会生效；4. 自定义覆盖：开发者可通过 application.yml/properties 配置文件，覆盖自动配置类的默认参数。

**学习建议**：学会查看自动配置报告，理解条件注解，尝试自定义Starter。

---

## SpringBoot条件注解详解

- **知识块 ID**：`JAVA-SPRING-006`
- **标签**：SpringBoot、条件注解、@Conditional
- **关联题目**：`JAVA-BASE-022` SpringBoot 自动配置的核心原理是什么

### 核心内容

SpringBoot提供了一系列条件注解，用于控制配置类或Bean是否生效。常用条件注解：@ConditionalOnClass（类路径存在指定类）、@ConditionalOnMissingBean（容器中不存在指定Bean）、@ConditionalOnProperty（配置文件中有指定属性）、@ConditionalOnWebApplication（当前是Web环境）等。这些注解使得自动配置更加灵活。

### 常见考点

- SpringBoot
- 条件注解
- @Conditional
- 自动配置
- @EnableAutoConfiguration
- starter

### 优秀回答要点

**JAVA-BASE-022 参考回答：**

SpringBoot 自动配置的核心是通过注解 + 配置文件，实现根据依赖自动加载配置类，无需开发者手动编写 XML/Java 配置，核心原理：1. 核心注解：@SpringBootApplication 包含 **@EnableAutoConfiguration**，是自动配置的入口；2. 配置加载：@EnableAutoConfiguration 通过 @Import 导入 AutoConfigurationImportSelector，该类会扫描META-INF/spring/factories文件，加载其中的自动配置类（如 DataSourceAutoConfiguration、RedisAutoConfiguration）；3. 条件过滤：自动配置类上添加 **@Conditional 系列注解 **（如 @ConditionalOnClass、@ConditionalOnMissingBean），仅当满足条件时（如存在对应依赖包、无自定义 Bean），才会生效；4. 自定义覆盖：开发者可通过 application.yml/properties 配置文件，覆盖自动配置类的默认参数。

**学习建议**：掌握常用条件注解的用法，理解其在自动配置中的作用。

---

## Spring IOC的优势

- **知识块 ID**：`JAVA-SPRING-007`
- **标签**：Spring、IOC、优势
- **关联题目**：`JAVA-BASE-035` 什么是 Spring 的 IOC？IOC 的优势是什么

### 核心内容

IOC（控制反转）的优势：1. 降低代码耦合，对象由容器管理，不依赖具体实现；2. 提高可测试性，可轻松注入mock对象；3. 便于扩展，新增实现只需修改配置；4. 统一管理对象生命周期；5. 代码更简洁，减少new操作。IOC是Spring的核心思想。

### 常见考点

- Spring
- IOC
- 优势
- 控制反转
- 依赖注入

### 优秀回答要点

**JAVA-BASE-035 参考回答：**

IOC 控制反转：将对象创建、依赖管理交给 Spring 容器。优势：解耦、便于测试、便于扩展、统一生命周期管理、降低代码侵入。

**学习建议**：体会IOC带来的好处，理解其设计理念。

---

## AOP概念详解

- **知识块 ID**：`JAVA-SPRING-008`
- **标签**：Spring、AOP、切面、通知、切点、连接点
- **关联题目**：`JAVA-BASE-036` 什么是 AOP？AOP 的核心概念与应用场景

### 核心内容

AOP（面向切面编程）通过预编译或动态代理实现横切关注点的统一处理。核心概念：切面（Aspect，切点和通知的结合）、通知（Advice，何时执行，如@Before）、切点（Pointcut，哪些方法）、连接点（JoinPoint，方法执行点）。Spring AOP基于动态代理（JDK或CGLIB）。

### 常见考点

- Spring
- AOP
- 切面
- 通知
- 切点
- 连接点
- SpringAOP

### 优秀回答要点

**JAVA-BASE-036 参考回答：**

AOP 面向切面编程，统一处理横切逻辑。核心：切面、切点、通知、连接点。场景：日志、事务、权限、限流、埋点、异常统一处理。

**学习建议**：掌握AOP术语，理解动态代理的实现。

---

## AOP应用场景

- **知识块 ID**：`JAVA-SPRING-009`
- **标签**：Spring、AOP、应用场景
- **关联题目**：`JAVA-BASE-036` 什么是 AOP？AOP 的核心概念与应用场景

### 核心内容

AOP常见应用场景：日志记录、事务管理、权限校验、性能监控、异常处理、缓存、参数校验等。通过AOP可以将这些与业务无关的代码抽离，提高模块化程度。例如，使用@Around统计方法执行时间。

### 常见考点

- Spring
- AOP
- 应用场景
- SpringAOP
- 切面
- 通知
- 切点

### 优秀回答要点

**JAVA-BASE-036 参考回答：**

AOP 面向切面编程，统一处理横切逻辑。核心：切面、切点、通知、连接点。场景：日志、事务、权限、限流、埋点、异常统一处理。

**学习建议**：结合实际项目思考AOP的应用，尝试实现自定义注解。

---

## Spring Bean生命周期

- **知识块 ID**：`JAVA-SPRING-010`
- **标签**：Spring、Bean生命周期、初始化、销毁
- **关联题目**：`JAVA-BASE-037` Spring Bean 的生命周期详细流程

### 核心内容

Spring Bean生命周期：实例化（通过构造器）-&gt; 属性赋值（填充依赖）-&gt; 调用Aware接口（如BeanNameAware）-&gt; BeanPostProcessor的postProcessBeforeInitialization -&gt; 初始化（@PostConstruct、InitializingBean）-&gt; BeanPostProcessor的postProcessAfterInitialization -&gt; 使用 -&gt; 销毁（@PreDestroy、DisposableBean）。理解生命周期有助于扩展点使用。

### 常见考点

- Spring
- Bean生命周期
- 初始化
- 销毁
- Bean 生命周期

### 优秀回答要点

**JAVA-BASE-037 参考回答：**

实例化→属性填充→Aware 接口→初始化前→初始化→初始化后→使用→销毁。

**学习建议**：掌握生命周期各个阶段，了解BeanPostProcessor的作用。

---

## Spring循环依赖解决原理

- **知识块 ID**：`JAVA-SPRING-011`
- **标签**：Spring、循环依赖、三级缓存
- **关联题目**：`JAVA-BASE-038` Spring 如何解决循环依赖？必须条件是什么

### 核心内容

Spring通过三级缓存解决单例setter注入的循环依赖：一级缓存singletonObjects存储完整Bean；二级缓存earlySingletonObjects存储提前曝光的Bean；三级缓存singletonFactories存储Bean工厂。创建Bean时，先放入三级缓存，出现循环依赖时从三级缓存获取工厂生成早期对象放入二级缓存，完成注入。必须满足单例、非构造器注入。

### 常见考点

- Spring
- 循环依赖
- 三级缓存
- 提前暴露

### 优秀回答要点

**JAVA-BASE-038 参考回答：**

Spring 通过三级缓存 + 提前暴露早期对象解决。必须条件：setter 注入、单例、非构造器注入。

**学习建议**：理解三级缓存的作用，知道为什么构造器注入无法解决。

---

## Spring事务传播机制

- **知识块 ID**：`JAVA-SPRING-012`
- **标签**：Spring、事务传播、REQUIRED、REQUIRES_NEW、NESTED
- **关联题目**：`JAVA-BASE-039` Spring 事务的传播机制有哪些？默认是什么

### 核心内容

Spring定义了7种事务传播行为：REQUIRED（默认，支持当前事务，没有则新建）、REQUIRES_NEW（新建事务，挂起当前）、NESTED（嵌套事务，基于保存点）、SUPPORTS、MANDATORY、NOT_SUPPORTED、NEVER。理解它们有助于控制事务边界。

### 常见考点

- Spring
- 事务传播
- REQUIRED
- REQUIRES_NEW
- NESTED

### 优秀回答要点

**JAVA-BASE-039 参考回答：**

共 7 种，默认REQUIRED。常用：REQUIRED、REQUIRES_NEW、NESTED、SUPPORTS、NOT_SUPPORTED 等。

**学习建议**：掌握常用传播行为，理解NESTED与REQUIRES_NEW的区别。

---

## Spring事务失效常见场景

- **知识块 ID**：`JAVA-SPRING-013`
- **标签**：Spring、事务失效、AOP、自调用
- **关联题目**：`JAVA-BASE-040` Spring 事务失效的常见场景有哪些

### 核心内容

事务失效常见场景：1. 方法非public；2. 自调用（同一类中调用事务方法，绕过代理）；3. try-catch吞掉异常且未抛出；4. 异常类型不对（默认只回滚RuntimeException和Error）；5. 传播机制设置不当；6. 多线程调用；7. 类未被Spring管理。需注意避免。

### 常见考点

- Spring
- 事务失效
- AOP
- 自调用
- private 方法
- try-catch

### 优秀回答要点

**JAVA-BASE-040 参考回答：**

1. 非 public 方法；2. 自调用；3.try-catch 吞异常；4. 异常类型不对；5. 非事务传播；6. 多线程；7. 类未被 Spring 管理。

**学习建议**：掌握失效原因，学会排查事务问题。

---

## @Transactional注解常用属性

- **知识块 ID**：`JAVA-SPRING-014`
- **标签**：Spring、@Transactional、事务属性
- **关联题目**：`JAVA-BASE-041` @Transactional 注解的常用属性及作用

### 核心内容

@Transactional常用属性：propagation（传播机制）、isolation（隔离级别）、timeout（超时）、readOnly（只读）、rollbackFor（指定回滚异常）、noRollbackFor（指定不回滚异常）、value（指定事务管理器）。合理设置可精确控制事务行为。

### 常见考点

- Spring
- @Transactional
- 事务属性
- rollbackFor
- propagation

### 优秀回答要点

**JAVA-BASE-041 参考回答：**

propagation、isolation、timeout、readOnly、rollbackFor、noRollbackFor。

**学习建议**：掌握各属性的含义，注意rollbackFor的用法。

---

## Spring事务失效的排查方法

- **知识块 ID**：`JAVA-SPRING-015`
- **标签**：Spring、事务失效、排查
- **关联题目**：`JAVA-BASE-040` Spring 事务失效的常见场景有哪些

### 核心内容

事务失效时，可按以下步骤排查：1. 检查方法是否public（Spring事务基于代理，private方法无效）；2. 检查是否自调用（同类中方法调用需通过代理对象，可使用AopContext.currentProxy()或注入自身）；3. 检查异常是否被try-catch吞没且未抛出；4. 检查异常类型：默认只回滚RuntimeException和Error，若需回滚其他异常，设置rollbackFor；5. 检查传播机制是否正确（如REQUIRED支持当前事务）；6. 检查数据源是否支持事务（如MyISAM不支持）；7. 检查是否在非Spring管理的线程中调用。

### 常见考点

- Spring
- 事务失效
- 排查
- AOP
- private 方法
- try-catch

### 优秀回答要点

**JAVA-BASE-040 参考回答：**

1. 非 public 方法；2. 自调用；3.try-catch 吞异常；4. 异常类型不对；5. 非事务传播；6. 多线程；7. 类未被 Spring 管理。

**学习建议**：掌握事务失效的常见原因和排查思路，编写健壮的事务代码。

---
