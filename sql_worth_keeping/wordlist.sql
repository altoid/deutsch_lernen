-- gimme all the words in a wordlist along with their tags.

use deutsch;
/*
select
    ww.wordlist_id,
    m.word,
    m.pos_name,
    m.word_id,
    ifnull(tag.tag, '') tag,
    ifnull(m2.attrvalue, '') article,
    ifnull(m.attrvalue, '') definition
from wordlist_word ww
left join mashup_v m
on   ww.word_id = m.word_id
and  m.attrkey = 'definition'
left join mashup_v m2
on   ww.word_id = m2.word_id
and  m2.attrkey = 'article'

left join tag on ww.wordlist_id = tag.wordlist_id and ww.word_id = tag.word_id

where ww.wordlist_id = 5527

;
*/

with wl_tags as
(
    select
        ww.wordlist_id,
        ww.word_id,
        ifnull (tag.tag, '') tag
    from
        wordlist_word ww
    left join tag
        on ww.wordlist_id = tag.wordlist_id
        and ww.word_id = tag.word_id
    where ww.wordlist_id = 5527
)

select
    wl_tags.tag,
    m.word,
    m.word_id,
    m.pos_name,
    ifnull(m2.attrvalue, '') article,
    ifnull(m.attrvalue, '') definition

from wl_tags

left join mashup_v m
on   wl_tags.word_id = m.word_id
and  m.attrkey = 'definition'
left join mashup_v m2
on   wl_tags.word_id = m2.word_id
and  m2.attrkey = 'article'

where tag in ('', 'dog', 'fleas')
order by word_id, tag
;
