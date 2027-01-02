# Web Components、HTML 基础与现代 JavaScript / Temporal 参考·Temporal 日期时区与多历法

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：Temporal 时间差与时长格式化 · Temporal 无时区数据与局部日期 · Temporal 全球事件协调 · 高精度时间戳排序 · 多历法支持

---

### Temporal 时间差与时长格式化（`ZonedDateTime.since/until` / `Duration` / `Intl.DurationFormat`）
- **场景信号**：“试用还剩几天”“订阅到期倒计时”“已运行多久”“SLA 窗口”“把 90 分钟显示成 1 小时 30 分”。
- **现代做法**：
  - 端点用 `Temporal.ZonedDateTime`；当前时间 `Temporal.Now.zonedDateTimeISO(tz)`，目标事件时区与系统不同就显式传 IANA 时区。
  - 日期串与时间串分开时用 `Temporal.PlainDate.from(d).toPlainDateTime(t).toZonedDateTime(tz)` 或 `.toZonedDateTime({timeZone:tz, plainTime:t})`，不要用模板字符串拼 ISO。
  - 已过去用 `now.since(start, opts)`，剩余用 `now.until(end, opts)`；`largestUnit`（`'year'`/`'month'`/`'day'`…）与 `smallestUnit`（如 `'minute'`）控制平衡与取整。ZonedDateTime 的差默认 `largestUnit:'hour'`（得到 `PT720H` 之类），要人类尺度必须显式传。
  - 独立时长：`Temporal.Duration.from({minutes:90}).round({largestUnit:'hour'})`；跨月/年/DST 平衡时必须给 `relativeTo`。
  - 比较时长：`Temporal.Duration.compare(d1, d2, {relativeTo})`，只要含 `years/months/weeks` 或跨 DST 就必须提供 `relativeTo`。
  - 面向用户用 `duration.toLocaleString(locale, {style:'long'|'short'|'narrow'|'digital'})`（即 `Intl.DurationFormat`）；`duration.toString()` 仅用于 ISO 8601 机器格式（API 载荷、`<time datetime>`）。
  - 是否过期看 `duration.sign < 0`；`PlainTime` 转 `HH:MM` 用 `.toPlainTime().toString({smallestUnit:'minute'})`，不要 `.slice(0,5)`。
- **取代的老写法**：`Date`/`getTime()` 毫秒相减后手算天数；手拼 `${y}y ${m}m`；字符串 `slice` 截时间。
- **最小示例**：
```js
const now = Temporal.Now.zonedDateTimeISO('America/New_York');
const left = now.until(end, { largestUnit: 'day', smallestUnit: 'minute' });
console.log(left.toLocaleString('zh-CN', { style: 'long' }), left.sign < 0 ? '已过期' : '');
```
- **降级/兼容**：`Temporal`【新近可用】（Chrome/Edge 144、Firefox 139 支持，Safari 不支持）。检测 `typeof Temporal === 'undefined'` 时动态加载 `temporal-polyfill`（约 15 KB min+gz），并显式 `globalThis.Temporal = module.Temporal`（导入不会自动全局化）；需要时补 `Date.prototype.toTemporalInstant = module.toTemporalInstant`。`Intl.DurationFormat`【新近可用】。
- **坑点**：Temporal 对象不可变，`add/subtract/round/with` 都返回新实例；不要为差值回退到 `Date` 算术（无时区日历数学、仅毫秒精度）。

### Temporal 无时区数据与局部日期（`PlainDate` / `PlainTime` / `PlainMonthDay` / `PlainYearMonth`）
- **场景信号**：“生日在西半球显示成前一天”“每天 9 点闹钟不论在哪”“信用卡到期年月”“每年 10 月 31 日”“每月账单日”。
- **现代做法**：
  - 按数据语义选最窄类型：完整日期 `PlainDate`、墙钟时间 `PlainTime`、无时区日期时间 `PlainDateTime`、每年重复的月日 `PlainMonthDay`、年月 `PlainYearMonth`（避免随意占位日号引发溢出）。
  - 从属性包构造 `PlainMonthDay`/`PlainYearMonth` 或使用非 ISO 历法时，显式传 `calendar`（如 `'iso8601'`）。
  - `PlainMonthDay` 先 `.toPlainDate({year})` 再做运算（二月长度取决于是否闰年）。
  - 月度循环用 `plainDate.add({months:1})`：默认 `overflow:'constrain'` 会把 1 月 31 日夹到 2 月末；需要不存在的日期报错则传 `{overflow:'reject'}`（抛 `RangeError`）。
  - 直接读 `.year/.month/.day`，比较用 `.equals()` 或 `compare()`，不用字符串、也不要用 `Intl.DateTimeFormat.formatToParts()` 取年月日。
  - 与遗留 `Date` 互转必须显式经 `Instant`：`plainDate.toZonedDateTime('UTC').toInstant()` 得到 `epochMilliseconds` 再 `new Date(ms)`（所选时区会决定存的瞬间，需在文档里说明）；反向 `Temporal.Instant.fromEpochMilliseconds(d.getTime())`（或 `d.toTemporalInstant()`）再 `.toZonedDateTimeISO(zone).toPlainDate()`，结果依赖时区，这正是日期漂移的风险。
  - 时区用 IANA 名称，不用固定偏移（`UTC-5` 在一年中的一部分时间会错）。
- **取代的老写法**：用 `Date` 存生日/到期月；以某个占位日号表示“年月”；手拼 ISO 字符串构造 `Date`。
- **最小示例**：
```js
const exp = Temporal.PlainYearMonth.from({ year: 2027, month: 12, calendar: 'iso8601' });
const expired = Temporal.PlainYearMonth.compare(exp, Temporal.Now.plainDateISO().toPlainYearMonth()) < 0;
const next = Temporal.PlainDate.from('2024-01-31').add({ months: 1 }); // 2024-02-29
```
- **降级/兼容**：【新近可用】，同上检测并按需加载 `temporal-polyfill`。
- **坑点**：Plain 类型不表示物理瞬间，日志/事件时间戳/跨时区排程必须用 `Instant` 或 `ZonedDateTime`；不要在 `PlainMonthDay` 上直接做算术。

### Temporal 全球事件协调（`ZonedDateTime.from` / `disambiguation` / `withTimeZone`）
- **场景信号**：“跨时区排会议”“夏令时当天的 2:30 怎么办”“显示东京当地时间”“检测日程落在夏令时间隙”。
- **现代做法**：
  - 绑定地点的事件用 `Temporal.ZonedDateTime.from('2025-03-09T02:30[America/New_York]', {disambiguation})`。
  - 想检测冲突用 `disambiguation:'reject'`：时间不存在（春季跳变）或重复（秋季回拨）时抛 `RangeError`，捕获后提示用户。
  - 想自动取合理值用默认 `'compatible'`。
  - 换算别处时间用 `.withTimeZone('Asia/Tokyo')`（返回新对象），展示用 `toLocaleString(locale, {hour:'numeric', minute:'2-digit'})`，不手工补零。
- **取代的老写法**：`Date` 加减小时手算偏移；`PlainDateTime` 表示全球事件（不带时区，无法处理 DST）。
- **最小示例**：
```js
const s = '2025-03-09T02:30[America/New_York]';
let conflict = false;
try { Temporal.ZonedDateTime.from(s, { disambiguation: 'reject' }); } catch (e) { conflict = e instanceof RangeError; }
const tokyo = Temporal.ZonedDateTime.from(s).withTimeZone('Asia/Tokyo');
```
- **降级/兼容**：【新近可用】，同上 polyfill 策略。
- **坑点**：`'reject'` 同时覆盖“不存在”和“重复”两种情形，捕获后无法仅靠异常区分，需另行判断。

### 高精度时间戳排序（`Temporal.Instant.from` / `Instant.compare`）
- **场景信号**：“日志/审计/遥测里微秒、纳秒时间戳排序错乱”“同一毫秒内的事件顺序不稳定”“计算两个事件间隔”。
- **现代做法**：
  - 用 `Temporal.Instant.from(isoString)` 解析来源记录的时间戳（保留完整纳秒），不要在浏览器里用 `Temporal.Now.instant()` 替代来源时间。
  - 排序比较器用 `Temporal.Instant.compare(a, b)`，直接传给 `sort`/`toSorted`；相等判断用 `a.equals(b)`。
  - 间隔：`curr.since(prev)` 得到 `Duration`，展示用 `gap.toLocaleString(locale, {style:'narrow'})`；序列化用 `instant.toString()`（总是 UTC、带 `Z`）。
  - 需要显示本地墙钟时间时 `instant.toZonedDateTimeISO(timeZone)`。
- **取代的老写法**：`new Date(ts)`/`Date.parse` 排序（截断到毫秒导致碰撞）；比较 `.toString()`；`compare(a,b)===0` 判相等。
- **最小示例**：
```js
const sorted = events.map(e => ({ ...e, t: Temporal.Instant.from(e.ts) }))
  .sort((a, b) => Temporal.Instant.compare(a.t, b.t));
const gap = sorted[1].t.since(sorted[0].t).toLocaleString('en-US', { style: 'narrow' });
```
- **降级/兼容**：【新近可用】；同上检测并加载 `temporal-polyfill`。
- **坑点**：
  - 浏览器里 `Temporal.Now.instant()` 被有意钳制到毫秒/微秒级（防计时攻击/指纹）；本地亚毫秒计时用 `performance.now()`/`performance.mark()`。
  - 不要把间隔压成单个 `Number`：`duration.total('nanoseconds')` 对约 104 天以上的跨度超出 `Number.MAX_SAFE_INTEGER` 而丢精度；`epochNanoseconds`（BigInt）相减虽精确但丢失单位结构，应保留 `Duration`。

### 多历法支持（`withCalendar` / `monthCode` / `monthsInYear` / `Intl.supportedValuesOf`）
- **场景信号**：“显示希伯来/伊斯兰/农历/日本年号日期”“按非公历遍历月份”“宗教或文化节日日期”。
- **现代做法**：
  - 用 `isoDate.withCalendar('hebrew')` 等把日期投影到目标历法，之后年月日都按该历法读取。
  - 使用前检测支持：`Intl.supportedValuesOf('calendar').includes(id)`（外包 `try/catch`），不支持时回退 ISO 并给出提示。
  - 有闰月的历法（希伯来、农历）用 `monthCode` 标识月份，而非数字 `month`。
  - 循环月份用 `monthsInYear`、月长用 `daysInMonth`，不要假定 12 个月/31 天；最后一个月判断用 `date.month === date.monthsInYear`。
  - 同一历法内比较用 `Temporal.PlainDate.compare()`，不手比年月日。
  - 展示用 `toLocaleString('en-u-ca-<id>', {day, month, year, era:'long'})`；有纪年的历法（日本、佛历）要显示 era。
- **取代的老写法**：基于公历 `Date` 手算农历；自拼日期字符串。
- **最小示例**：
```js
const d = Temporal.Now.plainDateISO().withCalendar('hebrew');
for (let m = 1; m <= d.monthsInYear; m++) console.log(m, d.with({ month: m }).daysInMonth);
d.toLocaleString('en-u-ca-hebrew', { year: 'numeric', month: 'long', day: 'numeric' });
```
- **降级/兼容**：【新近可用】，Safari 暂无原生，使用 `temporal-polyfill`；具体历法是否可用取决于运行环境的 `Intl`，要逐个检测。
- **坑点**：
  - `inLeapYear` 为真在阴阳历里可能多出一整个闰月，而不是只多一天。
  - 某些伊斯兰历变体依赖目视，环境的 `Intl` 通常用计算近似；关键的宗教/文化日期需向领域专家核实或使用专门库。
