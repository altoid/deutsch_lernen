use deutsch;

select distinct ifnull(tag.tag, '') tag
from wordlist_word ww
left join tag on
ww.wordlist_id = tag.wordlist_id
and ww.word_id = tag.word_id
where ww.wordlist_id = 5527
;
