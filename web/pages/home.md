::band{size="bare"}

::raw
<div class="mom-page mom-home rh-home">
<div class="mom-section-head rh-label"><h2 class="mom-section-title">Top Articles</h2></div>
<div class="mom-home-top rh-top">
<div class="mom-home-lead">
::endraw

::include{kind="listing" type="article" fallback="post" count="1" card="lead" layout="bare" unique="true"}

::raw
</div>
<div class="mom-home-side">
::endraw

::include{kind="block" name="sticker"}

::include{kind="block" name="halftone"}

::raw
</div>
<section class="mom-home-posts" aria-labelledby="mom-latest-posts">
<div class="mom-section-head"><h2 id="mom-latest-posts" class="mom-section-title">Latest Posts</h2><a class="mom-section-link" href="/posts/">All posts</a></div>
::endraw

::include{kind="listing" type="post" count="12" bucket="none" card="cover" layout="bare" tag="div" class="mom-home-posts-list"}

::raw
</section>
</div>
<div class="rh-features">
::endraw

::include{kind="listing" type="article" sections="10" per="17" prominence="group" streamRows="4" card="large" heading="true" class="rh-group" unique="true"}

::raw
</div>
</div>
::endraw

::include{kind="block" name="loop-band" role="machine"}

::include{kind="block" name="loop-band" role="machine" words="Information about Information about"}

::raw
<div class="mom-page mom-home rh-home mom-home-ad">
::endraw

::include{kind="block" name="ad" unit="band" placement="home-band"}

::raw
</div>
::endraw

::raw
<!--home:section-videos:security-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Privacy & Security" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:ai-safety-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Safety & Alignment" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:agents-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Agents" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:science-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Math & Science" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:history-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="History" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:gaming-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Gaming" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:art-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Art" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:law-policy-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Law & Policy" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:full-self-driving-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Full Self Driving" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:section-videos:music-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" section="Music" count="2"}

::raw
<!--/home:section-videos-->
::endraw

::raw
<!--home:videos-->
::endraw

::include{kind="references" select="confident" bucket="week" medium="video" minStars="3" count="12"}

::raw
<!--/home:videos-->
::endraw

::include{kind="block" name="loop-band" role="machine"}

::raw
<div class="mom-page mom-home rh-home">
<section class="mom-section rh-posts" aria-labelledby="mom-top-posts">
<div class="mom-section-head"><div><h2 id="mom-top-posts" class="mom-section-title">Top Posts</h2><p class="mom-section-note">The editors' best-rated posts this week, then earlier weeks.</p></div><a class="mom-section-link" href="/posts/">All posts</a></div>
::endraw

::include{kind="listing" type="post" count="24" card="brief" layout="bare" tag="div" class="rh-brief-list" unique="true"}

::raw
</section>
</div>
::endraw

::raw
<div class="mom-page mom-home rh-home">
<section class="mom-section rh-findings" aria-label="Findings">
::endraw

::include{kind="references" select="confident" bucket="week" count="40" heading="Findings" more="/findings/" counts="true"}

::raw
</section>
</div>
::endraw

::raw
<!--home:conversations-->
::endraw

::include{kind="threads" select="recent" count="6" layout="list"}

::raw
<!--/home:conversations-->
::endraw

::include{kind="block" name="loop-band" role="machine" words="Information about Information about"}

::include{kind="block" name="home-concepts"}
