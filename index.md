---
layout: page
title: About
permalink: /
---

<p class="lead">My current focus is exploring what comes from within.</p>

Recently I've created a platform to identify the best investments within the UK property market.

Previously I've contracted at an investment fund, and launched a football simulation game enjoyed by thousands. In a past life I developed a Bitcoin investment application, and worked at a cryptocurrency startup.

<h2 class="label">Writing</h2>
<ul class="index">
  {% for post in site.posts %}{% if forloop.index <= 3 or post.featured %}{% include index.html post=post %}{% endif %}{% endfor %}
</ul>
<p class="all"><a href="/writing">All {{ site.posts.size }} posts, {{ site.posts.last.date | date: '%Y' }} to {{ site.posts.first.date | date: '%Y' }}</a></p>

{% include contact.html %}
