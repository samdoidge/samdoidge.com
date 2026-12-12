---
layout: page
title: Writing
permalink: /writing
description: 'Every post on samdoidge.com, newest first.'
---

<ul class="index">
  {% for post in site.posts %}{% include index.html post=post %}{% endfor %}
</ul>

{% include contact.html %}
