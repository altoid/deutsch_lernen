from dlernen.decorators import js_validate_result
from dlernen.dlernen_json_schema import ARRAY_WORD_RESPONSE_SCHEMA, \
    ARRAY_DISPLAYABLE_WORD_SCHEMA, \
    WORD_TAG_RESPONSE_SCHEMA, \
    ARRAY_WORDLIST_METADATA_RESPONSE_SCHEMA

# no view functions here, just utilities needed by more than one blueprint.


def placeholder_string(itr):
    return ','.join(['%s'] * len(itr))


@js_validate_result(WORD_TAG_RESPONSE_SCHEMA)
def get_tags(cursor, wordlist_id, word_id):
    result = {
        "wordlist_id": wordlist_id,
        "word_id": word_id,
        "tags": []
    }

    sql = """
    select distinct ifnull(tag.tag, '') tag
    from wordlist_word ww
    left join tag on
    ww.wordlist_id = tag.wordlist_id
    and ww.word_id = tag.word_id
    where ww.wordlist_id=%(wordlist_id)s and ww.word_id=%(word_id)s
    """

    cursor.execute(sql, {
        "wordlist_id": wordlist_id,
        "word_id": word_id
    })
    rows = cursor.fetchall()
    result['tags'] = [x['tag'] for x in rows]

    return result


# returns two lists:  the word_ids that exist in the database and those that don't.
# it is guaranteed that:
#
# - the lists are disjoint
# - neither list has dups.
#
def check_word_ids(cursor, word_ids):
    if not word_ids:
        return [], []

    sql = """
    select distinct id word_id
    from word
    where id in (%(id_args)s)
    """ % {'id_args': placeholder_string(word_ids)}

    cursor.execute(sql, word_ids)
    rows = cursor.fetchall()
    known_ids = {x['word_id'] for x in rows}
    unknown_ids = set(word_ids) - known_ids

    return list(known_ids), list(unknown_ids)


# returns two lists:  the wordlist_ids that exist in the database and those that don't.
# it is guaranteed that:
#
# - the lists are disjoint
# - neither list has dups.
#
def check_wordlist_ids(cursor, wordlist_ids):
    if not wordlist_ids:
        return [], []

    sql = """
    select distinct id wordlist_id
    from wordlist
    where id in (%(id_args)s)
    """ % {'id_args': placeholder_string(wordlist_ids)}

    cursor.execute(sql, wordlist_ids)
    rows = cursor.fetchall()
    known_ids = {x['wordlist_id'] for x in rows}
    unknown_ids = set(wordlist_ids) - known_ids

    return list(known_ids), list(unknown_ids)


@js_validate_result(ARRAY_DISPLAYABLE_WORD_SCHEMA)
def get_displayable_words(cursor, word_ids):
    # for each in a list of word_ids, get the word info needed in order to display each word in a page:
    # definition, article (if noun), and the word itself.

    result = []
    if word_ids:
        word_ids = list(set(word_ids))  # remove dups

        sql = """
        select
            m1.word word,
            m1.pos_name pos_name,
            m0.word_id,
            ifnull(m1.attrvalue, '') definition,
            ifnull(m2.attrvalue, '') article
        from  mashup_v m0
        left  join mashup_v m1
        on    m0.word_id = m1.word_id
        and   m1.attrkey = 'definition'
        left  join mashup_v m2
        on    m0.word_id = m2.word_id
        and   m2.attrkey = 'article'
        where m1.word_id in (%(args)s)
        order by m1.word        
        """ % {'args': placeholder_string(word_ids)}

        cursor.execute(sql, word_ids)
        rows = cursor.fetchall()

        word_data = {(r['word'], r['word_id']):
            {
                'article': r['article'],
                'definition': r['definition'],
                'word': r['word'],
                'word_id': r['word_id'],
                'pos_name': r['pos_name'],
                'tags': ['']
            }
            for r in rows
        }

        result = list(word_data.values())

    return result


@js_validate_result(ARRAY_WORD_RESPONSE_SCHEMA)
def get_words_from_word_ids(cursor, word_ids):
    # returns empty array if nothing found.

    if not word_ids:
        return []

    word_ids = list(set(word_ids))  # remove dups

    sql = """
    select
        pos_name,
        word,
        word_id,
        notes,
        attrkey,
        attrvalue,
        sort_order
    from
        mashup_v
    where word_id in (%(args)s)
    """ % {
        'args': placeholder_string(word_ids)
    }

    cursor.execute(sql, word_ids)
    rows = cursor.fetchall()

    if not rows:
        return []

    # take the rows returned by the query and morph them into a dict mapping word ids to WORD_RESPONSE_SCHEMA objects.
    temp_result = {
    }
    for r in rows:
        if r['word_id'] not in temp_result:
            temp_result[r['word_id']] = {
                'attributes': []
            }

        attr = {
            "attrkey": r['attrkey'],
            "attrvalue": r['attrvalue'],
            "sort_order": r['sort_order']
        }
        temp_result[r['word_id']]['pos_name'] = r['pos_name']
        temp_result[r['word_id']]['word'] = r['word']
        temp_result[r['word_id']]['word_id'] = r['word_id']
        temp_result[r['word_id']]['notes'] = r['notes']
        temp_result[r['word_id']]['attributes'].append(attr)

    result = list(temp_result.values())
    for r in result:
        r['attributes'] = sorted(r['attributes'], key=lambda x: x['sort_order'])

    return result


# helper function.  returns a list of all of the word_ids in the given wordlists.  works for
# standard and for smart lists.  since we are using UNION and not UNION ALL, there will be no dups
# in the result.
#
# this should be called from within a context manager, e.g.
#
# with closing(connect(**current_app.config['DSN'])) as dbh, closing(dbh.cursor(dictionary=True)) as cursor:
#     get_word_ids_from_wordlists(cursor, wordlist_ids)
#
def get_word_ids_from_wordlists(cursor, wordlist_ids):
    if not wordlist_ids:
        return []

    wordlist_args = placeholder_string(wordlist_ids)

    sql_for_standard_lists = [
        """
    select distinct word_id
    from wordlist_word
    where wordlist_id in (%(wordlist_args)s)
    """ % {'wordlist_args': wordlist_args}
    ]

    # make a UNION out of this and all the sqlcode routines for all the word lists
    sql = """
    select sqlcode
    from wordlist
    where id in (%(wordlist_args)s)
    and sqlcode is not NULL
    """ % {'wordlist_args': wordlist_args}

    cursor.execute(sql, wordlist_ids)
    rows = cursor.fetchall()

    smartlist_clauses = list(map(lambda x: x['sqlcode'], rows))

    sql = ') UNION ('.join(sql_for_standard_lists + smartlist_clauses)
    sql = '( %s )' % sql

    cursor.execute(sql, (*wordlist_ids,))

    rows = cursor.fetchall()

    result = list(map(lambda x: x['word_id'], rows))

    return result


@js_validate_result(ARRAY_WORDLIST_METADATA_RESPONSE_SCHEMA)
def get_wordlist_metadata(cursor, wordlist_ids):
    # empty wordlist_ids means GET ALL

    where_clause = """where wordlist.id in (%(args)s)""" % {'args': placeholder_string(wordlist_ids)} if wordlist_ids \
        else ''

    sql = """
        with wordlist_counts as
        (
            select wordlist_id, sum(c) lcount from
            (
                select wordlist_id, count(*) c
                from wordlist_word
                group by wordlist_id
            ) a
            group by wordlist_id
        )
        select name, id wordlist_id, ifnull(lcount, 0) count, sqlcode, citation
        from wordlist
        left join wordlist_counts wc on wc.wordlist_id = wordlist.id
        %(where_clause)s
        order by name
        """ % {'where_clause': where_clause}

    cursor.execute(sql, wordlist_ids)
    metadata_rows = cursor.fetchall()

    if not metadata_rows:
        return []

    # the connector is returning the count as a Decimal, have to convert it to int
    for r in metadata_rows:
        r['count'] = int(r['count'])

    smartlists = list(filter(lambda x: x['sqlcode'] is not None, metadata_rows))

    # construct a single sql query from all of the sqlcodes, which will give the word counts by wordlist_id
    # as fetched by the sqlcodes.  the query will look like this:
    #
    # sql = """
    # with omg as (
    # select 666 wordlist_id, word_id from
    # (
    # <sqlcode for wordlist 666>
    # ) a666
    # UNION
    # select 555 wordlist_id, word_id from
    # (
    # <sqlcode for wordlist 555>
    # ) a555
    # UNION ...
    # )
    # select wordlist_id, count(*) count
    # from omg
    # group by wordlist_id
    # """

    wordlist_id_to_metadata = {x['wordlist_id']: x for x in metadata_rows}

    if smartlists:
        selectors = [
            """
            select %(wordlist_id)s wordlist_id, word_id from (
            %(sqlcode)s
            ) a%(wordlist_id)s 
            """ % {
                'wordlist_id': x['wordlist_id'],
                'sqlcode': x['sqlcode']
            }
            for x in smartlists
        ]

        sql = ' UNION '.join(selectors)
        sql = """
            with omg as
            (
            %(sql)s
            )
            select wordlist_id, count(*) listcount
            from omg
            group by wordlist_id
            """ % {'sql': sql}

        cursor.execute(sql)
        smartlist_counts = cursor.fetchall()

        for x in smartlist_counts:
            wordlist_id_to_metadata[x['wordlist_id']]['count'] = x['listcount']

    result = list(wordlist_id_to_metadata.values())
    for r in result:
        if r['sqlcode']:
            r['list_type'] = 'smart'
        elif r['count'] > 0:
            r['list_type'] = 'standard'
        else:
            r['list_type'] = 'empty'

    return result


