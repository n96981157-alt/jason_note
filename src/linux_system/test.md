# eBPF学习实践系列（六） – bpftrace学习和使用

bpftrace学习和使用

## 1\. 背景[](#1-背景)

前面学习bcc和libbpf时，提到Brendan Gregg等大佬们编写的工具集（几个示意图可参考：[eBPF学习实践系列（一） – 初识eBPF](https://xiaodongq.github.io/2024/06/06/ebpf_learn/) ），这些工具已经能提供很丰富的功能了。

但是想自己跟踪一些想要的个性化信息时，需要基于Python或者C/C++写逻辑，写完后有时还要调试各类编译问题，于是学习下
```plaintext
bpftrace
```
的使用，实践中更容易上手。

小结下近期的eBPF学习历程：  
[![eBPF学习历程](https://xiaodongq.github.io/images/2024-06-28-ebpf-learn-record.png)](https://xiaodongq.github.io/images/2024-06-28-ebpf-learn-record.png)

_说明：本博客作为个人学习实践笔记，可供参考但非系统教程，可能存在错误或遗漏，欢迎指正。若需系统学习，建议参考原链接。_

## 2\. bpftrace说明[](#2-bpftrace说明)

bpftrace是一种针对较近期的Linux内核（4.x系列起）中eBPF的高级跟踪语言。bpftrace利用
```plaintext
LLVM
```
作为后端，将脚本编译为BPF字节码，并借助
```plaintext
BCC
```
与Linux BPF系统进行交互，同时也利用了Linux现有的跟踪功能，包括内核动态跟踪（
```plaintext
kprobes
```
）、用户级动态跟踪（
```plaintext
uprobes
```
）及
```plaintext
tracepoint
```
。

bpftrace语言受到了awk、C语言以及先驱跟踪工具如
```plaintext
DTrace
```
和
```plaintext
SystemTap
```
的启发，并由[Alastair Robertson](https://github.com/ajor)创建。

项目主页：[bpftrace](https://github.com/bpftrace/bpftrace)

bpftrace内部结构示意图：  
[![bpftrace内部结构](https://xiaodongq.github.io/images/bpftrace_internals_2018.png)](https://xiaodongq.github.io/images/bpftrace_internals_2018.png)

bpftrace提供的追踪类型：  
[![bpftrace提供的追踪类型](https://xiaodongq.github.io/images/bpftrace_probes_2018.png)](https://xiaodongq.github.io/images/bpftrace_probes_2018.png)

## 3\. bpftrace/BCC/libbpf对比[](#3-bpftracebcclibbpf对比)

这三种方式各有优缺点，在实际的生产环境中都有大量的应用（[参考](https://time.geekbang.org/column/article/484207)）：

> -   **bpftrace 通常用在快速排查和定位系统上，它支持用单行脚本的方式来快速开发并执行一个 eBPF 程序。**不过，bpftrace 的功能有限，不支持特别复杂的 eBPF 程序，也依赖于 BCC 和 LLVM 动态编译执行。
> -   **BCC 通常用在开发复杂的 eBPF 程序中，其内置的各种小工具也是目前应用最为广泛的 eBPF 小程序。**不过，BCC 也不是完美的，它依赖于 LLVM 和内核头文件才可以动态编译和加载 eBPF 程序。
> -   **libbpf 是从内核中抽离出来的标准库，用它开发的 eBPF 程序可以直接分发执行，这样就不需要每台机器都安装 LLVM 和内核头文件了。**不过，它要求内核开启 BTF 特性，需要非常新的发行版才会默认开启（如 RHEL 8.2+ 和 Ubuntu 20.10+ 等）。
> 
> 在实际应用中，你可以根据你的内核版本、内核配置、eBPF 程序复杂度，以及是否允许安装内核头文件和 LLVM 等编译工具等，来选择最合适的方案。

## 4\. 基本用法[](#4-基本用法)

查看github上bpftrace项目的一行使用教程：[tutorial\_one\_liners](https://github.com/bpftrace/bpftrace/blob/master/docs/tutorial_one_liners.md)，里面提供了12个简单的使用说明。 (也可以看这篇译文：[bpftrace一行教程](https://eunomia.dev/zh/tutorials/bpftrace-tutorial/))

记录下自己运行环境的bcc和bpftrace、llvm版本（有的环境发现有问题）

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ ~ <span class="o">]</span><span class="nv">$ </span>rpm <span class="nt">-qa</span>|grep bpftr
bpftrace-0.12.1-3.el8.x86_64
<span class="o">[</span>root@xdlinux ➜ ~ <span class="o">]</span><span class="nv">$ </span>rpm <span class="nt">-qa</span>|grep bcc
bcc-0.19.0-4.el8.x86_64
bcc-tools-0.19.0-4.el8.x86_64
python3-bcc-0.19.0-4.el8.x86_64
<span class="o">[</span>root@xdlinux ➜ ~ <span class="o">]</span><span class="nv">$ </span>rpm <span class="nt">-qa</span>|grep llvm
llvm-libs-12.0.1-2.module_el8.5.0+918+ed335b90.x86_64
llvm-12.0.1-2.module_el8.5.0+918+ed335b90.x86_64
</pre></td></tr></tbody></table>


```

前面eBPF学习基础后，理解和使用bpftrace就比较丝滑了，很多直接可用的轮子。

### 4.1. 列出所有探针[](#41-列出所有探针)

```plaintext
bpftrace -l 'tracepoint:syscalls:sys_enter_*'
```

支持通配符，如
```plaintext
*
```
和
```plaintext
?
```

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ events <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-l</span> <span class="s1">'tracepoint:skb:*'</span>
tracepoint:skb:consume_skb
tracepoint:skb:kfree_skb
tracepoint:skb:skb_copy_datagram_iovec
</pre></td></tr></tbody></table>


```

### 4.2. Hello World[](#42-hello-world)

```plaintext
bpftrace -e 'BEGIN { printf("hello world\n"); }'
```

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ events <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-e</span> <span class="s1">'BEGIN { printf("hello world\n"); }'</span>
Attaching 1 probe...
hello world
</pre></td></tr></tbody></table>


```

### 4.3. 探测文件打开[](#43-探测文件打开)

```plaintext
bpftrace -e 'tracepoint:syscalls:sys_enter_openat { printf("%s %s\n", comm, str(args.filename)); }'
```

-   ```plaintext
    common
    ```
     是内建变量，表示当前进程名。还有其他内建变量如： pid、tid
-   访问上下文中的成员变量时，低版本使用
    ```plaintext
    args->filename
    ```
    方式访问成员，用错时会报错提示的
-   ```plaintext
    str()
    ```
    把一个指针转换成字符串

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
</pre></td><td class="rouge-code"><pre><span class="c"># centos8.5这里，用-&gt;访问</span>
<span class="o">[</span>root@xdlinux ➜ events <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-e</span> <span class="s1">'tracepoint:syscalls:sys_enter_openat { printf("%s %s\n", comm, str(args-&gt;filename)); }'</span>
Attaching 1 probe...
irqbalance /proc/interrupts
irqbalance /proc/stat
irqbalance /proc/irq/32/smp_affinity
irqbalance /proc/irq/30/smp_affinity
</pre></td></tr></tbody></table>


```

### 4.4. 按进程名统计系统调用次数[](#44-按进程名统计系统调用次数)

```plaintext
bpftrace -e 'tracepoint:raw_syscalls:sys_enter { @[comm] = count(); }'
```

-   ```plaintext
    @[comm] = count()
    ```
     表示定义一个map，形式为
    ```plaintext
    map<comm, count()>
    ```
    ，还可以给map命名
-   ```plaintext
    count()
    ```
    是一个map函数

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ events <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-e</span> <span class="s1">'tracepoint:raw_syscalls:sys_enter { @[comm] = count(); }'</span>
Attaching 1 probe...
^C

  @[sedispatch]: 1
  @[gmain]: 4
  @[in:imjournal]: 12
  @[sshd]: 17
  @[dockerd]: 35
  @[NetworkManager]: 44
  @[tuned]: 54
  @[bpftrace]: 64
  @[containerd]: 230

<span class="c"># 给map命名，@test</span>
<span class="o">[</span>root@xdlinux ➜ events <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-e</span> <span class="s1">'tracepoint:raw_syscalls:sys_enter { @test[comm] = count(); }'</span>
Attaching 1 probe...
^C

  @test[sssd]: 1
  @test[sedispatch]: 2
  @test[sssd_be]: 5
  @test[sssd_nss]: 5
  @test[gmain]: 6
</pre></td></tr></tbody></table>


```

### 4.5. read()返回值分布统计[](#45-read返回值分布统计)

过滤进程pid，并进行直方图统计，这里跟踪 tracepoint

```plaintext
bpftrace -e 'tracepoint:syscalls:sys_exit_read /pid == 18644/ { @bytes = hist(args.ret); }'
```

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
21
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ events <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-e</span> <span class="s1">'tracepoint:syscalls:sys_exit_read /pid == 1481/ { @bytes = hist(args-&gt;ret); }'</span>
Attaching 1 probe...
^C

@bytes: 
<span class="o">(</span>..., 0<span class="o">)</span>              70 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|
<span class="o">[</span>0]                   27 |@@@@@@@@@@@@@@@@@@@@                                |
<span class="o">[</span>1]                   15 |@@@@@@@@@@@                                         |
<span class="o">[</span>2, 4<span class="o">)</span>                 3 |@@                                                  |
<span class="o">[</span>4, 8<span class="o">)</span>                 0 |                                                    |
<span class="o">[</span>8, 16<span class="o">)</span>                0 |                                                    |
<span class="o">[</span>16, 32<span class="o">)</span>              26 |@@@@@@@@@@@@@@@@@@@                                 |
<span class="o">[</span>32, 64<span class="o">)</span>               9 |@@@@@@                                              |
<span class="o">[</span>64, 128<span class="o">)</span>             12 |@@@@@@@@                                            |
<span class="o">[</span>128, 256<span class="o">)</span>             9 |@@@@@@                                              |
<span class="o">[</span>256, 512<span class="o">)</span>             4 |@@                                                  |
<span class="o">[</span>512, 1K<span class="o">)</span>              2 |@                                                   |
<span class="o">[</span>1K, 2K<span class="o">)</span>               1 |                                                    |
<span class="o">[</span>2K, 4K<span class="o">)</span>               1 |                                                    |
<span class="o">[</span>4K, 8K<span class="o">)</span>               0 |                                                    |
<span class="o">[</span>8K, 16K<span class="o">)</span>              7 |@@@@@                                               |
</pre></td></tr></tbody></table>


```

可以看到 ret 是返回值，对应的是读取的长度

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
11
12
13
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ events <span class="o">]</span><span class="nv">$ </span><span class="nb">cat </span>syscalls/sys_exit_read/format 
name: sys_exit_read
ID: 671
format:
  field:unsigned short common_type<span class="p">;</span>	offset:0<span class="p">;</span>	size:2<span class="p">;</span>	signed:0<span class="p">;</span>
  field:unsigned char common_flags<span class="p">;</span>	offset:2<span class="p">;</span>	size:1<span class="p">;</span>	signed:0<span class="p">;</span>
  field:unsigned char common_preempt_count<span class="p">;</span>	offset:3<span class="p">;</span>	size:1<span class="p">;</span>	signed:0<span class="p">;</span>
  field:int common_pid<span class="p">;</span>	offset:4<span class="p">;</span>	size:4<span class="p">;</span>	signed:1<span class="p">;</span>

  field:int __syscall_nr<span class="p">;</span>	offset:8<span class="p">;</span>	size:4<span class="p">;</span>	signed:1<span class="p">;</span>
  field:long ret<span class="p">;</span>	offset:16<span class="p">;</span>	size:8<span class="p">;</span>	signed:1<span class="p">;</span>

print <span class="nb">fmt</span>: <span class="s2">"0x%lx"</span>, REC-&gt;ret
</pre></td></tr></tbody></table>


```

### 4.6. 动态跟踪read()内核态中返回的字节数[](#46-动态跟踪read内核态中返回的字节数)

```plaintext
bpftrace -e 'kretprobe:vfs_read { @bytes = lhist(retval, 0, 2000, 200); }'
```

跟踪 kretprobe，系统支持的 kretprobe 追踪点列表可以查看 
```plaintext
bpftrace -l 'kretprobe:*'
```

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ events <span class="o">]</span><span class="nv">$ </span> bpftrace <span class="nt">-e</span> <span class="s1">'kretprobe:vfs_read { @bytes = lhist(retval, 0, 2000, 200); }'</span>
Attaching 1 probe...
^C

@bytes: 
<span class="o">(</span>..., 0<span class="o">)</span>              12 |                                                    |
<span class="o">[</span>0, 200<span class="o">)</span>             906 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|
<span class="o">[</span>200, 400<span class="o">)</span>            75 |@@@@                                                |
<span class="o">[</span>400, 600<span class="o">)</span>            18 |@                                                   |
<span class="o">[</span>600, 800<span class="o">)</span>            11 |                                                    |
<span class="o">[</span>800, 1000<span class="o">)</span>          173 |@@@@@@@@@                                           |
<span class="o">[</span>1000, 1200<span class="o">)</span>          23 |@                                                   |
<span class="o">[</span>1200, 1400<span class="o">)</span>           4 |                                                    |
<span class="o">[</span>1400, 1600<span class="o">)</span>           5 |                                                    |
<span class="o">[</span>1600, 1800<span class="o">)</span>           6 |                                                    |
<span class="o">[</span>1800, 2000<span class="o">)</span>          15 |                                                    |
<span class="o">[</span>2000, ...<span class="o">)</span>          276 |@@@@@@@@@@@@@@@                                     |
</pre></td></tr></tbody></table>


```

### 4.7. 各进程read()调用的时间[](#47-各进程read调用的时间)

```plaintext
bpftrace -e 'kprobe:vfs_read { @start[tid] = nsecs; } kretprobe:vfs_read /@start[tid]/ { @ns[comm] = hist(nsecs - @start[tid]); delete(@start[tid]); }'
```

统计不同进程花在
```plaintext
read()
```
上面的时间，各自按花费时间区间以直方图展示，单位是ns

定义2个map，利用tid作为标识进行关联

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
27
28
29
30
31
32
33
34
35
36
37
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ ~ <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-e</span> <span class="s1">'kprobe:vfs_read { @start[tid] = nsecs; } kretprobe:vfs_read /@start[tid]/ { @ns[comm] = hist(nsecs - @start[tid]); delete(@start[tid]); }'</span>
Attaching 2 probes...

^C

<span class="c"># 下面结果暂时先用#注释，貌似影响博客解析</span>
<span class="c"># @ns[NetworkManager]: </span>
<span class="c"># [4K, 8K)               2 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|</span>

<span class="c"># @ns[containerd]: </span>
<span class="c"># [8K, 16K)              2 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|</span>

<span class="c"># @ns[dockerd]: </span>
<span class="c"># [8K, 16K)              1 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|</span>
<span class="c"># [16K, 32K)             1 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|</span>

<span class="c"># @ns[sshd]: </span>
<span class="c"># [4K, 8K)               2 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|</span>
<span class="c"># [8K, 16K)              0 |                                                    |</span>
<span class="c"># [16K, 32K)             2 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|</span>

<span class="c"># @ns[in:imjournal]: </span>
<span class="c"># [4K, 8K)               7 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|</span>
<span class="c"># [8K, 16K)              1 |@@@@@@@                                             |</span>

<span class="c"># @ns[irqbalance]: </span>
<span class="c"># [256, 512)             3 |@@@@@@@@@@@@@@@@@@@                                 |</span>
<span class="c"># [512, 1K)              4 |@@@@@@@@@@@@@@@@@@@@@@@@@@                          |</span>
<span class="c"># [1K, 2K)               2 |@@@@@@@@@@@@@                                       |</span>
<span class="c"># [2K, 4K)               0 |                                                    |</span>
<span class="c"># [4K, 8K)               1 |@@@@@@                                              |</span>
<span class="c"># [8K, 16K)              8 |@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@|</span>
<span class="c"># [16K, 32K)             3 |@@@@@@@@@@@@@@@@@@@                                 |</span>
<span class="c"># [32K, 64K)             0 |                                                    |</span>
<span class="c"># [64K, 128K)            1 |@@@@@@                                              |</span>

<span class="c"># @start[6395]: 91660555397772</span>
</pre></td></tr></tbody></table>


```

### 4.8. 统计进程级别的事件[](#48-统计进程级别的事件)

```plaintext
bpftrace -e 'tracepoint:sched:sched* { @[probe] = count(); } interval:s:5 { exit(); }'
```

统计
```plaintext
tracepoint:sched:sched*
```
形式的tracepoint在5s内的触发次数

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ ~ <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-e</span> <span class="s1">'tracepoint:sched:sched* { @[probe] = count(); } interval:s:5 { exit(); }'</span>
Attaching 25 probes...


@[tracepoint:sched:sched_migrate_task]: 1
@[tracepoint:sched:sched_wake_idle_without_ipi]: 24
@[tracepoint:sched:sched_stat_runtime]: 480
@[tracepoint:sched:sched_wakeup]: 547
@[tracepoint:sched:sched_waking]: 556
@[tracepoint:sched:sched_switch]: 1005
</pre></td></tr></tbody></table>


```

### 4.9. 跟踪内核函数堆栈[](#49-跟踪内核函数堆栈)

```plaintext
bpftrace -e 'profile:hz:99 { @[kstack] = count(); }'
```

采集On-CPU的内核堆栈及对应的统计次数，采样频率99Hz

```plaintext
profile:hz:99
```
：所有cpu都以
```plaintext
99
```
赫兹的频率采样分析内核栈。为了采集足够的内核信息，这里的
```plaintext
99
```
够用了，为什么不是正好
```plaintext
100
```
，这是由于采样频率可能与其他定时事件步调一致，所以
```plaintext
99
```
赫兹是一个理想的选择

**
```plaintext
kstack
```
 返回内核调用栈**。另外
```plaintext
ustack
```
可以分析用户级调用栈\*\*

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
27
28
29
30
31
32
33
34
</pre></td><td class="rouge-code"><pre><span class="o">[</span>root@xdlinux ➜ ~ <span class="o">]</span><span class="nv">$ </span>bpftrace <span class="nt">-e</span> <span class="s1">'profile:hz:99 { @[kstack] = count(); }'</span>
Attaching 1 probe...
^C

@[
    load_balance+5
    rebalance_domains+700
    __do_softirq+215
    irq_exit+247
    smp_apic_timer_interrupt+116
    apic_timer_interrupt+15
    cpuidle_enter_state+219
    cpuidle_enter+44
    do_idle+564
    cpu_startup_entry+111
    start_secondary+411
    secondary_startup_64_no_verify+194
<span class="o">]</span>: 1
@[
    cpuidle_enter_state+219
    cpuidle_enter+44
    do_idle+564
    cpu_startup_entry+111
    start_kernel+1309
    secondary_startup_64_no_verify+194
<span class="o">]</span>: 221
@[
    cpuidle_enter_state+219
    cpuidle_enter+44
    do_idle+564
    cpu_startup_entry+111
    start_secondary+411
    secondary_startup_64_no_verify+194
<span class="o">]</span>: 6497
</pre></td></tr></tbody></table>


```

### 4.10. 调度器跟踪[](#410-调度器跟踪)

```plaintext
bpftrace -e 'tracepoint:sched:sched_switch { @[kstack] = count(); }'
```

### 4.11. 块级别I/O跟踪[](#411-块级别io跟踪)

```plaintext
bpftrace -e 'tracepoint:block:block_rq_issue { @ = hist(args.bytes); }'
```

### 4.12. 内核结构跟踪[](#412-内核结构跟踪)

使用内核动态跟踪技术跟踪
```plaintext
vfs_read()
```
函数，该函数的(
```plaintext
struct path *
```
)作为第一个参数。

path.bt脚本内容：

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
11
</pre></td><td class="rouge-code"><pre><span class="cp">#ifndef BPFTRACE_HAVE_BTF
</span><span class="c1">// 没有BTF时手动指定必要的内核头文件</span>
<span class="cp">#include</span> <span class="cpf">&lt;linux/path.h&gt;</span><span class="cp">
#include</span> <span class="cpf">&lt;linux/dcache.h&gt;</span><span class="cp">
#endif
</span>
<span class="c1">// kprobe跟踪类型</span>
<span class="n">kprobe</span><span class="o">:</span><span class="n">vfs_open</span>
<span class="p">{</span>
    <span class="n">printf</span><span class="p">(</span><span class="s">"open path: %s</span><span class="se">\n</span><span class="s">"</span><span class="p">,</span> <span class="n">str</span><span class="p">(((</span><span class="k">struct</span> <span class="n">path</span> <span class="o">*</span><span class="p">)</span><span class="n">arg0</span><span class="p">)</span><span class="o">-&gt;</span><span class="n">dentry</span><span class="o">-&gt;</span><span class="n">d_name</span><span class="p">.</span><span class="n">name</span><span class="p">));</span>
<span class="p">}</span>
</pre></td></tr></tbody></table>


```

执行示例：

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
</pre></td><td class="rouge-code"><pre><span class="c"># bpftrace path.bt</span>
Attaching 1 probe...
open path: dev
open path: if_inet6
open path: retrans_time_ms
<span class="o">[</span>...]
</pre></td></tr></tbody></table>


```

## 5\. bpftrace tools[](#5-bpftrace-tools)

bpftrace项目的 [tools](https://github.com/bpftrace/bpftrace/tree/master/tools) 目录下有很多直接可用的工具，作为平时使用和开发参考都是值得去看的。

若是yum安装的bpftrace，tools默认安装在：
```plaintext
/usr/share/bpftrace/tools
```

过滤tcp相关的bpftrace脚本，可以用看到之前bcc tools里面的几个熟面孔

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
</pre></td><td class="rouge-code"><pre>➜  /Users/xd/Documents/workspace/repo/bpftrace/tools git:<span class="o">(</span>master<span class="o">)</span> <span class="nb">ls</span> <span class="nt">-ltr</span> |grep tcp|grep .bt
<span class="nt">-rwxr-xr-x</span>  1 xd  staff  1976  6 29 10:07 tcpaccept.bt
<span class="nt">-rwxr-xr-x</span>  1 xd  staff  1869  6 29 10:07 tcpconnect.bt
<span class="nt">-rwxr-xr-x</span>  1 xd  staff  2689  6 29 10:07 tcpdrop.bt
<span class="nt">-rwxr-xr-x</span>  1 xd  staff  3005  6 29 10:07 tcplife.bt
<span class="nt">-rwxr-xr-x</span>  1 xd  staff  2340  6 29 10:07 tcpretrans.bt
<span class="nt">-rwxr-xr-x</span>  1 xd  staff   962  6 29 10:07 tcpsynbl.bt
</pre></td></tr></tbody></table>


```

简单看一下tcpdrop.bt内容：（对比BCC和libbpf开发，这里省了很多事，当然先不考虑通用移植性）

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
11
12
13
14
15
16
17
18
19
20
21
22
23
24
25
26
27
28
29
30
31
32
33
34
35
36
37
38
39
40
41
42
43
44
45
46
47
48
49
50
51
52
53
54
55
56
57
58
59
60
61
62
63
64
65
66
67
68
69
70
71
72
73
74
75
76
77
78
79
80
81
82
83
84
85
86
87
88
89
90
91
92
93
94
95
96
97
98
</pre></td><td class="rouge-code"><pre><span class="c">#!/usr/bin/env bpftrace</span>
/<span class="k">*</span>
 <span class="k">*</span> tcpdrop.bt   Trace TCP kernel-dropped packets/segments.
 <span class="k">*</span>              For Linux, uses bpftrace and eBPF.
 <span class="k">*</span>
 <span class="k">*</span> USAGE: tcpdrop.bt
 <span class="k">*</span>
 <span class="k">*</span> This is a bpftrace version of the bcc tool of the same name.
 <span class="k">*</span>
 <span class="k">*</span> This provides information such as packet details, socket state, and kernel
 <span class="k">*</span> stack trace <span class="k">for </span>packets/segments that were dropped via kfree_skb.
 <span class="k">*</span> It cannot show tcp flags.
 <span class="k">*</span>
<span class="c">#  当前这个脚本对内核是有要求的。对于老版本内核old下面有一个对应脚本：tools/old/tcpdrop.bt</span>
 <span class="k">*</span> For Linux 5.17+ <span class="o">(</span>see tools/old <span class="k">for </span>script <span class="k">for </span>lower versions<span class="o">)</span><span class="nb">.</span>
 <span class="k">*</span>
 <span class="k">*</span> Copyright <span class="o">(</span>c<span class="o">)</span> 2018 Dale Hamel.
 <span class="k">*</span> Licensed under the Apache License, Version 2.0 <span class="o">(</span>the <span class="s2">"License"</span><span class="o">)</span>
 <span class="k">*</span>
 <span class="k">*</span> 23-Nov-2018	Dale Hamel	created this.
 <span class="k">*</span> 01-Oct-2022	Rong Tao	use tracepoint:skb:kfree_skb
 <span class="k">*</span>/

<span class="c">#ifndef BPFTRACE_HAVE_BTF</span>
<span class="c">#include &lt;linux/socket.h&gt;</span>
<span class="c">#include &lt;net/sock.h&gt;</span>
<span class="c">#else</span>
/<span class="k">*</span>
 <span class="k">*</span> With BTF providing types, socket headers are not needed.
 <span class="k">*</span> We only need to supply the preprocessor defines <span class="k">in </span>this script.
 <span class="k">*</span> AF_INET/AF_INET6 are part of the stable arch-independent Linux ABI
 <span class="k">*</span>/
<span class="c">#define AF_INET   2</span>
<span class="c">#define AF_INET6 10</span>
<span class="c">#endif</span>

BEGIN
<span class="o">{</span>
  <span class="nb">printf</span><span class="o">(</span><span class="s2">"Tracing tcp drops. Hit Ctrl-C to end.</span><span class="se">\n</span><span class="s2">"</span><span class="o">)</span><span class="p">;</span>
  <span class="nb">printf</span><span class="o">(</span><span class="s2">"%-8s %-8s %-16s %-21s %-21s %-8s</span><span class="se">\n</span><span class="s2">"</span>, <span class="s2">"TIME"</span>, <span class="s2">"PID"</span>, <span class="s2">"COMM"</span>, <span class="s2">"SADDR:SPORT"</span>, <span class="s2">"DADDR:DPORT"</span>, <span class="s2">"STATE"</span><span class="o">)</span><span class="p">;</span>

  // See https://github.com/torvalds/linux/blob/master/include/net/tcp_states.h
  <span class="c"># 定义map</span>
  @tcp_states[1] <span class="o">=</span> <span class="s2">"ESTABLISHED"</span><span class="p">;</span>
  @tcp_states[2] <span class="o">=</span> <span class="s2">"SYN_SENT"</span><span class="p">;</span>
  @tcp_states[3] <span class="o">=</span> <span class="s2">"SYN_RECV"</span><span class="p">;</span>
  @tcp_states[4] <span class="o">=</span> <span class="s2">"FIN_WAIT1"</span><span class="p">;</span>
  @tcp_states[5] <span class="o">=</span> <span class="s2">"FIN_WAIT2"</span><span class="p">;</span>
  @tcp_states[6] <span class="o">=</span> <span class="s2">"TIME_WAIT"</span><span class="p">;</span>
  @tcp_states[7] <span class="o">=</span> <span class="s2">"CLOSE"</span><span class="p">;</span>
  @tcp_states[8] <span class="o">=</span> <span class="s2">"CLOSE_WAIT"</span><span class="p">;</span>
  @tcp_states[9] <span class="o">=</span> <span class="s2">"LAST_ACK"</span><span class="p">;</span>
  @tcp_states[10] <span class="o">=</span> <span class="s2">"LISTEN"</span><span class="p">;</span>
  @tcp_states[11] <span class="o">=</span> <span class="s2">"CLOSING"</span><span class="p">;</span>
  @tcp_states[12] <span class="o">=</span> <span class="s2">"NEW_SYN_RECV"</span><span class="p">;</span>
<span class="o">}</span>

<span class="c"># 跟踪 skb:kfree_skb 这个tracepoint</span>
tracepoint:skb:kfree_skb
<span class="o">{</span>
  <span class="c"># args 是上下文，根据前面的eBPF学习可知，可利用tracefs或者 bpftrace -lv tracepoint:skb:kfree_skb 查看</span>
  <span class="c"># reason是后面内核版本加的字段</span>
  <span class="nv">$reason</span> <span class="o">=</span> args.reason<span class="p">;</span>
  <span class="c"># 变量定义和访问都用`$xxx`形式</span>
  <span class="nv">$skb</span> <span class="o">=</span> <span class="o">(</span>struct sk_buff <span class="k">*</span><span class="o">)</span>args.skbaddr<span class="p">;</span>
  <span class="nv">$sk</span> <span class="o">=</span> <span class="o">((</span>struct sock <span class="k">*</span><span class="o">)</span> <span class="nv">$skb</span>-&gt;sk<span class="o">)</span><span class="p">;</span>
  <span class="nv">$inet_family</span> <span class="o">=</span> <span class="nv">$sk</span>-&gt;__sk_common.skc_family<span class="p">;</span>

  <span class="k">if</span> <span class="o">(</span><span class="nv">$reason</span> <span class="o">&gt;</span> SKB_DROP_REASON_NOT_SPECIFIED <span class="o">&amp;&amp;</span>
      <span class="o">(</span><span class="nv">$inet_family</span> <span class="o">==</span> AF_INET <span class="o">||</span> <span class="nv">$inet_family</span> <span class="o">==</span> AF_INET6<span class="o">))</span> <span class="o">{</span>
    <span class="k">if</span> <span class="o">(</span><span class="nv">$inet_family</span> <span class="o">==</span> AF_INET<span class="o">)</span> <span class="o">{</span>
      <span class="nv">$daddr</span> <span class="o">=</span> ntop<span class="o">(</span><span class="nv">$sk</span>-&gt;__sk_common.skc_daddr<span class="o">)</span><span class="p">;</span>
      <span class="nv">$saddr</span> <span class="o">=</span> ntop<span class="o">(</span><span class="nv">$sk</span>-&gt;__sk_common.skc_rcv_saddr<span class="o">)</span><span class="p">;</span>
    <span class="o">}</span> <span class="k">else</span> <span class="o">{</span>
      <span class="nv">$daddr</span> <span class="o">=</span> ntop<span class="o">(</span><span class="nv">$sk</span>-&gt;__sk_common.skc_v6_daddr.in6_u.u6_addr8<span class="o">)</span><span class="p">;</span>
      <span class="nv">$saddr</span> <span class="o">=</span> ntop<span class="o">(</span><span class="nv">$sk</span>-&gt;__sk_common.skc_v6_rcv_saddr.in6_u.u6_addr8<span class="o">)</span><span class="p">;</span>
    <span class="o">}</span>
    <span class="nv">$lport</span> <span class="o">=</span> <span class="nv">$sk</span>-&gt;__sk_common.skc_num<span class="p">;</span>
    <span class="nv">$dport</span> <span class="o">=</span> <span class="nv">$sk</span>-&gt;__sk_common.skc_dport<span class="p">;</span>

    // Destination port is big endian, it must be flipped
    <span class="nv">$dport</span> <span class="o">=</span> bswap<span class="o">(</span><span class="nv">$dport</span><span class="o">)</span><span class="p">;</span>

    <span class="nv">$state</span> <span class="o">=</span> <span class="nv">$sk</span>-&gt;__sk_common.skc_state<span class="p">;</span>
    <span class="nv">$statestr</span> <span class="o">=</span> @tcp_states[<span class="nv">$state</span><span class="o">]</span><span class="p">;</span>

    <span class="nb">time</span><span class="o">(</span><span class="s2">"%H:%M:%S "</span><span class="o">)</span><span class="p">;</span>
    <span class="nb">printf</span><span class="o">(</span><span class="s2">"%-8d %-16s "</span>, pid, <span class="nb">comm</span><span class="o">)</span><span class="p">;</span>
    <span class="nb">printf</span><span class="o">(</span><span class="s2">"%39s:%-6d %39s:%-6d %-10s</span><span class="se">\n</span><span class="s2">"</span>, <span class="nv">$saddr</span>, <span class="nv">$lport</span>, <span class="nv">$daddr</span>, <span class="nv">$dport</span>, <span class="nv">$statestr</span><span class="o">)</span><span class="p">;</span>
    <span class="nb">printf</span><span class="o">(</span><span class="s2">"%s</span><span class="se">\n</span><span class="s2">"</span>, kstack<span class="o">)</span><span class="p">;</span>
  <span class="o">}</span>
<span class="o">}</span>

END
<span class="o">{</span>
  <span class="c"># 清理前面定义的map</span>
  clear<span class="o">(</span>@tcp_states<span class="o">)</span><span class="p">;</span>
<span class="o">}</span>
</pre></td></tr></tbody></table>


```

## 6\. 基本语法[](#6-基本语法)

具体见：[bpftrace(8) Manual Page](https://github.com/bpftrace/bpftrace/blob/master/man/adoc/bpftrace.adoc)

下面只列举几个语法相关示例：

-   注释：
    ```plaintext
    //
    ```
    或者
    ```plaintext
    /* */
    ```
    
-   数组：
    ```plaintext
    int a[] = {1,2,3}
    ```
    
-   map：
    ```plaintext
    @name[key] = expression
    ```
    ，key也可以是多变量组合：
    ```plaintext
    @name[key1,key2] = expression
    ```
    
-   指针：和C类似，但是bpftrace中，需要用指针的形式读取变量

```


<table class="rouge-table"><tbody><tr><td class="rouge-gutter gl"><pre class="lineno">1
2
3
4
5
6
7
8
9
10
</pre></td><td class="rouge-code"><pre>struct MyStruct <span class="o">{</span>
  int a<span class="p">;</span>
<span class="o">}</span>

kprobe:dummy <span class="o">{</span>
  <span class="nv">$ptr</span> <span class="o">=</span> <span class="o">(</span>struct MyStruct <span class="k">*</span><span class="o">)</span> arg0<span class="p">;</span>
  <span class="nv">$st</span> <span class="o">=</span> <span class="k">*</span><span class="nv">$ptr</span><span class="p">;</span>
  print<span class="o">(</span><span class="nv">$st</span>.a<span class="o">)</span><span class="p">;</span>
  print<span class="o">(</span><span class="nv">$ptr</span>-&gt;a<span class="o">)</span><span class="p">;</span>
<span class="o">}</span>
</pre></td></tr></tbody></table>


```

内建变量：

-   ```plaintext
    $1
    ```
    、
    ```plaintext
    $2
    ```
    等，传给bpftrace程序的第几个参数，如果传入的是字符串，用str()查看其内容
-   ```plaintext
    arg0
    ```
    、
    ```plaintext
    arg1
    ```
    等，传给待跟踪函数的参数，用于kprobes, uprobes, usdt。**注意：
    ```plaintext
    arg0
    ```
    是指第一个参数，即从0开始**，
-   ```plaintext
    args
    ```
    ，跟踪函数的所有参数的结构体，用于tracepoint, kfunc, and uprobe
-   ```plaintext
    comm
    ```
    当前线程(current thread)
-   ```plaintext
    cpu
    ```
     当前处理bpf程序的CPU ID
-   ```plaintext
    func
    ```
     当前被跟踪的函数(用于kprobe、uprobe)
-   ```plaintext
    pid
    ```
     当前进程pid（Process ID of the current thread，当前线程对应的进程）
-   ```plaintext
    tid
    ```
     当前线程id
-   ```plaintext
    return
    ```
     关键字，当前退出probe。和exit()的差别是return不退出bpftrace
-   ```plaintext
    retval
    ```
     被跟踪函数的返回值（用于kretprobe, uretprobe, kretfunc）

函数：

-   ```plaintext
    bswap(类型)
    ```
    （包含
    ```plaintext
    uint8 bswap(uint8 n)
    ```
    、
    ```plaintext
    uint16 bswap(uint16 n)
    ```
    、32、64）  -   按byte翻转字节序。对于8字节数，结果不变
    
-   ```plaintext
    buf_t buf(void * data, [int64 length])
    ```
      -   从data里面读取length长度的数据，length定义类型是int64
      -   返回的
          ```plaintext
          buf_t
          ```
          对象，可以用
          ```plaintext
          %r
          ```
          格式化输出十进制字符串：
          ```plaintext
          printf("%r\n", buf(kaddr("avenrun"), 8));
          ```
    
-   ```plaintext
    void exit()
    ```
     退出程序
-   ```plaintext
    kstack()
    ```
     内核调用栈  -   基于BPF的stack maps实现，即 [BPF\_MAP\_TYPE\_STACK](https://ebpf-docs.dylanreimerink.nl/linux/map-type/BPF_MAP_TYPE_STACK/)
      -   比如：
          ```plaintext
          kprobe:ip_output { @[kstack()] = count(); }
          ```
          ，统计各堆栈出现次数
    
-   ```plaintext
    inet_t ntop([int64 af, ] int addr)
    ```
    ，把ipv4/ipv6转换成点分十进制形式，也可第一个参数显式指定协议族(如AF\_INET)
-   ```plaintext
    char addr[4] pton(const string *addr_v4)
    ```
     相对于上面是反的，这里是地址转成网络序

probe：

-   可以在一行里追踪多个probe，如 
    ```plaintext
    kprobe:tcp_reset,kprobe:tcp_v4_rcv { xxx }
    ```
    
-   也可以用通配符 
    ```plaintext
    kprobe:tcp_* { xxx }
    ```
    
-   ```plaintext
    BEGIN
    ```
    /
    ```plaintext
    END
    ```
    ，是特殊的bpftrace运行时内建事件，分别在其他probe之前及之后触发
-   大部probe类型都有缩写，如 
    ```plaintext
    kprobe:f
    ```
    可缩写为
    ```plaintext
    k:f
    ```
    ，
    ```plaintext
    tracepoint:f
    ```
    可缩写为
    ```plaintext
    t:f
    ```
    （各具体小节有shortname说明）

示例：

跟踪短时进程：
```plaintext
bpftrace -e 'tracepoint:syscalls:sys_enter_execve,tracepoint:syscalls:sys_enter_execveat { printf("%-6d %-8s", pid, comm); join(args->argv);}'
```
 （join把字符串数组格式的参数用空格拼接起来）

## 7\. 小结[](#7-小结)

学习了解bpftrace和基本用法，跟BCC、libbpf做了简单对比

## 8\. 参考[](#8-参考)

1、[bpftrace](https://github.com/bpftrace/bpftrace)

2、[tutorial\_one\_liners](https://github.com/bpftrace/bpftrace/blob/master/docs/tutorial_one_liners.md)

3、[bpftrace一行教程](https://eunomia.dev/zh/tutorials/bpftrace-tutorial/)

4、[bpftrace(8) Manual Page](https://github.com/bpftrace/bpftrace/blob/master/man/adoc/bpftrace.adoc)

5、[07 内核跟踪（上）：如何查询内核中的跟踪点？](https://time.geekbang.org/column/article/484207)

6、GPT
