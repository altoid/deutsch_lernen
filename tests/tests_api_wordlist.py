import unittest
from dlernen import create_app
from flask import url_for
import json
import random
import string
from pprint import pprint
from dlernen.api_wordlist import UNTAGGED


def cleanupWordID(client, word_id):
    client.delete(url_for('api_word.delete_word', word_id=word_id))


def cleanupWordlistID(client, wordlist_id):
    client.delete(url_for('api_wordlist.delete_wordlist', wordlist_id=wordlist_id))


class TestAPIWordlistGetUntaggedWords(unittest.TestCase):
    app = None
    app_context = None
    client = None
    POSName = None

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(
            TESTING=True,
        )

        cls.POSName = cls.app.extensions.get('POSName')
        cls.client = cls.app.test_client()
        cls.app_context = cls.app.app_context()
        cls.app_context.push()

    @classmethod
    def tearDownClass(cls):
        cls.app_context.pop()

    def createWordlist(self):
        list_name = "%s_%s" % (self.id(), ''.join(random.choices(string.ascii_lowercase, k=20)))
        add_payload = {
            'name': list_name
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        wordlist_id = obj['wordlist_id']
        self.addCleanup(cleanupWordlistID, self.client, wordlist_id)

        return list_name, wordlist_id

    def createWord(self):
        word = ''.join(random.choices(string.ascii_lowercase, k=10))

        add_payload = {
            "word": word,
            "pos_name": self.POSName.ADJECTIVE,
        }
        r = self.client.post(url_for('api_word.add_word'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        word_id = obj['word_id']
        self.addCleanup(cleanupWordID, self.client, word_id)

        return word, word_id

    def assignWordAndTags(self, wordlist_id, word_id, tags=None):
        payload = {
            'word_ids': [
                word_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        if tags:
            payload = [
                {
                    'word_id': word_id,
                    'tags': tags
                }
            ]
            r = self.client.post(url_for('api_wordlist_tag.add_tags',
                                         wordlist_id=wordlist_id),
                                 json=payload)
            self.assertEqual(201, r.status_code)

    # create a list with 3 words:
    # word1 - tag is aoeu
    # word2 - tag is asdf
    # word3 - no tag

    def setUp(self):
        self.list_name, self.wordlist_id = self.createWordlist()
        self.word1, self.word1_id = self.createWord()
        self.word2, self.word2_id = self.createWord()
        self.word3, self.word3_id = self.createWord()

        self.addCleanup(cleanupWordlistID, self.client, self.wordlist_id)
        self.addCleanup(cleanupWordID, self.client, self.word1_id)
        self.addCleanup(cleanupWordID, self.client, self.word2_id)
        self.addCleanup(cleanupWordID, self.client, self.word3_id)

        self.assignWordAndTags(self.wordlist_id, self.word1_id, tags=['aoeu'])
        self.assignWordAndTags(self.wordlist_id, self.word2_id, tags=['asdf'])
        self.assignWordAndTags(self.wordlist_id, self.word3_id)

    # do nothing, just make sure that setUpClass and tearDownClaass work
    def test_nothing(self):
        pass

    # 1. fetch only the word tagged 'aoeu'
    def test1(self):
        url = url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id, tag=['aoeu'])
        r = self.client.get(url)
        self.assertEqual(200, r.status_code)

        obj = json.loads(r.data)

        self.assertEqual(1, len(obj['words']))
        word0 = obj['words'][0]

        self.assertEqual(self.word1_id, word0['word_id'])

    # 2. fetch only the untagged word
    def test2(self):
        url = url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id, tag=[UNTAGGED])
        r = self.client.get(url)
        self.assertEqual(200, r.status_code)

        obj = json.loads(r.data)

        self.assertEqual(1, len(obj['words']))
        word0 = obj['words'][0]

        self.assertEqual(self.word3_id, word0['word_id'])

    # 3. fetch both tag='bla'&tag='untagged'
    def test3(self):
        url = url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id, tag=[UNTAGGED, 'aoeu'])
        r = self.client.get(url)
        self.assertEqual(200, r.status_code)

        obj = json.loads(r.data)

        self.assertEqual(2, len(obj['words']))
        test_word_ids = sorted([x['word_id'] for x in obj['words']])
        control_word_ids = sorted([self.word1_id, self.word3_id])

        self.assertCountEqual(control_word_ids, test_word_ids)

    # 4. fetch all words
    def test4(self):
        url = url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id)
        r = self.client.get(url)
        self.assertEqual(200, r.status_code)

        obj = json.loads(r.data)

        self.assertEqual(3, len(obj['words']))
        test_word_ids = sorted([x['word_id'] for x in obj['words']])
        control_word_ids = sorted([self.word1_id, self.word3_id, self.word2_id])

        self.assertCountEqual(control_word_ids, test_word_ids)


class TestAPIWordlistCreateDelete(unittest.TestCase):
    app = None
    app_context = None
    client = None

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(
            TESTING=True,
        )

        cls.client = cls.app.test_client()
        cls.app_context = cls.app.app_context()
        cls.app_context.push()

    @classmethod
    def tearDownClass(cls):
        cls.app_context.pop()

    # do nothing, just make sure that setUpClass and tearDownClaass work
    def test_nothing(self):
        pass

    # check that create and delete work
    def test1(self):
        list_name = "%s_%s" % (self.id(), ''.join(random.choices(string.ascii_lowercase, k=20)))
        add_payload = {
            'name': list_name
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        wordlist_id = obj['wordlist_id']

        # delete it
        r = self.client.delete(url_for('api_wordlist.delete_wordlist', wordlist_id=wordlist_id))
        self.assertEqual(200, r.status_code)

        # make sure it's gone
        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=wordlist_id))
        self.assertEqual(404, r.status_code)

    # create a list without a name; should not succeed
    def test2(self):
        add_payload = {
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        self.assertEqual(400, r.status_code)

    # create a list with sqlcode and a list of word ids; should not succeed
    def test3(self):
        list_name = "%s_%s" % (self.id(), ''.join(random.choices(string.ascii_lowercase, k=20)))
        add_payload = {
            'name': list_name,
            'sqlcode': """select id word_id from word where word = 'geben'""",
            'word_ids': [1, 2, 3]
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        self.assertEqual(400, r.status_code)


class TestAPIWordlistBatchDelete(unittest.TestCase):
    app = None
    app_context = None
    client = None

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(
            TESTING=True,
        )

        cls.client = cls.app.test_client()
        cls.app_context = cls.app.app_context()
        cls.app_context.push()

    @classmethod
    def tearDownClass(cls):
        cls.app_context.pop()

    # do nothing, just make sure that setUpClass and tearDownClaass work
    def test_nothing(self):
        pass

    def test_batch_delete(self):
        # create two lists, delete them in one request, make sure they are gone.
        list_name_1 = "%s_%s" % (self.id(), ''.join(random.choices(string.ascii_lowercase, k=20)))
        add_payload = {
            'name': list_name_1
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        wordlist_id_1 = obj['wordlist_id']
        self.addCleanup(cleanupWordlistID, self.client, wordlist_id_1)

        list_name_2 = "%s_%s" % (self.id(), ''.join(random.choices(string.ascii_lowercase, k=20)))
        add_payload = {
            'name': list_name_2
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        wordlist_id_2 = obj['wordlist_id']
        self.addCleanup(cleanupWordlistID, self.client, wordlist_id_2)

        delete_these = [wordlist_id_1, wordlist_id_2]

        r = self.client.put(url_for('api_wordlist.delete_wordlists'), json=delete_these)
        self.assertEqual(200, r.status_code)

        # make sure they are gone
        url = url_for('api_wordlist.get_wordlist', wordlist_id=wordlist_id_1)
        r = self.client.get(url)
        self.assertEqual(404, r.status_code)

        url = url_for('api_wordlist.get_wordlist', wordlist_id=wordlist_id_2)
        r = self.client.get(url)
        self.assertEqual(404, r.status_code)

    def test_batch_delete_nothing(self):
        r = self.client.put(url_for('api_wordlist.delete_wordlists'), json=[])
        self.assertEqual(200, r.status_code)


class TestAPIWordlist(unittest.TestCase):
    app = None
    app_context = None
    client = None
    POSName = None

    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(
            TESTING=True,
        )

        cls.POSName = cls.app.extensions.get('POSName')
        cls.client = cls.app.test_client()
        cls.app_context = cls.app.app_context()
        cls.app_context.push()

    @classmethod
    def tearDownClass(cls):
        cls.app_context.pop()

    def createWordlist(self):
        list_name = "%s_%s" % (self.id(), ''.join(random.choices(string.ascii_lowercase, k=20)))
        add_payload = {
            'name': list_name
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        wordlist_id = obj['wordlist_id']
        self.addCleanup(cleanupWordlistID, self.client, wordlist_id)

        return list_name, wordlist_id

    def createWord(self):
        word = ''.join(random.choices(string.ascii_lowercase, k=10))

        add_payload = {
            "word": word,
            "pos_name": self.POSName.ADJECTIVE,
        }
        r = self.client.post(url_for('api_word.add_word'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        word_id = obj['word_id']
        self.addCleanup(cleanupWordID, self.client, word_id)

        return word, word_id

    # the setup for this class creates a list with just a name and no content.
    # no tearDown method is needed thanks to our friend addCleanup
    def setUp(self):
        self.list_name, self.wordlist_id = self.createWordlist()
        self.word1, self.word1_id = self.createWord()
        self.word2, self.word2_id = self.createWord()

    # do nothing, just make sure that setUp works
    def test_nothing(self):
        pass

    # the list setUp creates should exist and be empty.
    def test_get_extant(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('empty', obj['list_type'])

    def test_get_nonexistent(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=6666666))
        self.assertEqual(404, r.status_code)

    # test basic add - in one request, add everything we can add in a single request
    def test_create_dumb_list(self):
        payload = {
            'word_ids': [
                self.word1_id
            ],
            'notes': 'important notes'
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual(1, len(obj['words']))
        self.assertEqual('standard', obj['list_type'])

    # add word to list
    def test_add_words_to_list(self):
        payload = {
            'word_ids': [
                self.word1_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        payload = {
            'word_ids': [
                self.word1_id,  # already there, should be a noop
                self.word2_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        control = {self.word1, self.word2}
        experiment = {x['word'] for x in obj['words']}

        self.assertCountEqual(control, experiment)

    # update list with empty payload --> noop
    def test_update_contents_empty_payload(self):
        metadata_payload = {
            'sqlcode': """select id word_id from word where word = 'geben'"""
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=metadata_payload)
        self.assertEqual(200, r.status_code)

        update_payload = {
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=update_payload)
        self.assertEqual(200, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        for k in metadata_payload.keys():
            self.assertEqual(metadata_payload[k], obj[k])

        self.assertTrue(len(obj['words']) > 0)

    # adding a bad word id does not cause error, but the id will not be placed into the list.
    def test_add_bad_word_id(self):
        bad_id = self.word1_id * 2
        payload = {
            'word_ids': [bad_id]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        word_ids = [x['word_id'] for x in obj['words']]
        self.assertTrue(bad_id not in word_ids)

    # remove word by id from list
    def test_remove_word_by_id(self):
        payload = {
            'word_ids': [
                self.word1_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual(1, len(obj['words']))

        payload = {
            "word_ids": [self.word1_id]
        }
        url = url_for('api_wordlist.delete_from_wordlist', wordlist_id=self.wordlist_id)
        r = self.client.put(url, json=payload)
        self.assertEqual(200, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual(0, len(obj['words']))
        self.assertEqual('empty', obj['list_type'])

    # make sure an invalid payload returns a 400
    def test_garbage_payload(self):
        payload = {
            'bull': 'shit'
        }
        url = url_for('api_wordlist.delete_from_wordlist', wordlist_id=self.wordlist_id)
        r = self.client.put(url, json=payload)
        self.assertEqual(400, r.status_code)

    # update list with notes as empty string
    def test_update_notes_to_empty_string(self):
        payload = {
            'notes': ''
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        # make sure the notes were cleared

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        obj = json.loads(r.data)
        self.assertEqual('', obj['notes'])

    # for notes, leading and trailing whitespace should not be clipped.
    def test_notes_leading_trailing_whitespace(self):
        notes = """


 blank lines before
and after


        """
        payload = {
            'notes': notes
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        obj = json.loads(r.data)
        self.assertEqual(notes, obj['notes'])

    # update list with notes as None
    def test_update_notes_to_None(self):
        notes = 'euioeuiaoeuaoeu'
        payload = {
            'notes': notes
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        obj = json.loads(r.data)
        self.assertEqual(notes, obj['notes'])

        # set notes to None - should succeed

        payload = {
            'notes': None
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        # make sure the notes were cleared

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        obj = json.loads(r.data)
        self.assertIsNone(obj['notes'])

    # update something other than the notes and make sure the notes didn't get bashed
    def test_update_does_not_affect_notes(self):
        notes = 'anhtoednaoehduntaeo'
        payload = {
            'notes': notes
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        # add some words then check the notes

        payload = {
            'word_ids': [
                self.word1_id,
                self.word2_id
            ]
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

        # make sure the notes were unaffected

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        result = json.loads(r.data)
        self.assertEqual(notes, result['notes'])

    # add code to dumb list --> not allowed if list has words
    def test_add_code_to_dumb_list(self):
        # not allowed
        add_payload = {
            'word_ids': [
                self.word1_id,
                self.word2_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=add_payload)
        self.assertEqual(200, r.status_code)

        update_payload = {
            'sqlcode': 'select id word_id from word where id = 555'
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=update_payload)
        self.assertEqual(400, r.status_code)

    # add words to smart list --> not allowed.
    def test_add_words_to_smart_list(self):
        # not allowed
        payload = {
            'sqlcode': 'select id word_id from word where id = 555'
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('smart', obj['list_type'])

        payload = {
            'word_ids': [
                self.word1_id,
                self.word2_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(409, r.status_code)

    # get with bullshit wordlist id
    def test_get_bullshit_wordlist_id(self):
        url = url_for('api_wordlist.get_wordlist', wordlist_id=6666666)
        r = self.client.get(url)
        self.assertEqual(404, r.status_code)

    # tests for changing list type; many cases

    # change list type: create empty, change to standard
    def test_change_list_type_empty_to_standard(self):

        update_payload = {
            'word_ids': [
                self.word1_id,
                self.word2_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id),
                            json=update_payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('standard', obj['list_type'])

    # change list type: create smart, change to empty
    def test_change_list_type_smart_to_empty(self):
        payload = {
            'sqlcode': 'select id word_id from word where id = 555'
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('smart', obj['list_type'])

        payload = {
            'sqlcode': None
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('empty', obj['list_type'])

    # there is no test for create standard, change to smart
    # because this can't be done in one request.  we have to empty the list first
    # then change to smart.

    # change list type: create standard, change to empty
    def test_change_list_type_standard_to_empty(self):
        payload = {
            'word_ids': [
                self.word1_id,
                self.word2_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('standard', obj['list_type'])
        self.assertEqual(2, len(obj['words']))

        # remove the words
        payload = {
            'word_ids': [
                self.word1_id,
                self.word2_id
            ]
        }
        url = url_for('api_wordlist.delete_from_wordlist', wordlist_id=self.wordlist_id)
        r = self.client.put(url, json=payload)
        self.assertEqual(200, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        obj = json.loads(r.data)

        self.assertEqual('empty', obj['list_type'])
        self.assertEqual(0, len(obj['words']))

    # removing words from a smart list should not be possible.  let's verify that.
    def test_remove_words_from_smart_list(self):
        payload = {
            'sqlcode': 'select id word_id from word where id = 555'
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('smart', obj['list_type'])

        url = url_for('api_wordlist.delete_from_wordlist', wordlist_id=self.wordlist_id)

        r = self.client.put(url, json={
            "word_ids": [self.word1_id],
        })

        self.assertEqual(409, r.status_code)

    def test_update_with_word_ids_and_sqlcode(self):
        # the mutual exclusivity of word_ids and sqlcode is enforced in the json schema.
        payload = {
            'word_ids': [self.word1_id, self.word2_id],
            'sqlcode': 'select id word_id from word where id = %s' % self.word1_id
        }

        # NB should be 409, but the 400 here is a json schema validation error that comes from the decorator.
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(400, r.status_code)

    # update smart list with empty word_id list ==> ok
    def test_update_smart_list_1(self):
        payload = {
            'sqlcode': 'select id word_id from word where id = %s' % self.word1_id
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('smart', obj['list_type'])

        payload = {
            'word_ids': []
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

    # update smart list with words already in the list ==> ok
    def test_update_smart_list_2(self):
        payload = {
            'sqlcode': 'select id word_id from word where id = %s' % self.word1_id
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('smart', obj['list_type'])

        payload = {
            'word_ids': [self.word1_id]
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

    # update smart list with words not in the list ==> 409
    def test_update_smart_list_3(self):
        payload = {
            'sqlcode': 'select id word_id from word where id = %s' % self.word1_id
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('smart', obj['list_type'])

        payload = {
            'word_ids': [self.word2_id]
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(409, r.status_code)

    # update smart list with words in the list and not in the list ==> 409
    def test_update_smart_list_4(self):
        payload = {
            'sqlcode': 'select id word_id from word where id = %s' % self.word1_id
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('smart', obj['list_type'])

        payload = {
            'word_ids': [self.word1_id, self.word2_id]
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(409, r.status_code)

    # update smart list with words not in the list, but also attempt to update other things, e.g. citation
    # ==> 400, citation not changed
    def test_update_smart_list_5(self):
        original_citation = 'driving while stupid'
        payload = {
            'sqlcode': 'select id word_id from word where id = %s' % self.word1_id,
            'citation': original_citation
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual('smart', obj['list_type'])

        payload = {
            'word_ids': [self.word1_id, self.word2_id],
            'citation': """shouldn't see this"""
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=self.wordlist_id), json=payload)
        self.assertEqual(409, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)
        self.assertEqual(original_citation, obj['citation'])


class TestAPIWordlistGetWordIDs(unittest.TestCase):
    app = None
    app_context = None
    client = None
    POSName = None
    
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(
            TESTING=True,
        )

        cls.POSName = cls.app.extensions.get('POSName')
        cls.client = cls.app.test_client()
        cls.app_context = cls.app.app_context()
        cls.app_context.push()

    @classmethod
    def tearDownClass(cls):
        cls.app_context.pop()

    # the setup for this class creates two lists and two words.
    #
    # list1:  word1 word2
    # list2:        word2 word3
    #
    # i.e. one of the words is in both lists.
    def setUp(self):
        self.list_name_1 = "%s_%s" % (self.id(), ''.join(random.choices(string.ascii_lowercase, k=20)))
        add_payload = {
            'name': self.list_name_1
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        obj = json.loads(r.data)
        self.wordlist1_id = obj['wordlist_id']
        self.addCleanup(cleanupWordlistID, self.client, self.wordlist1_id)

        self.list_name_2 = "%s_%s" % (self.id(), ''.join(random.choices(string.ascii_lowercase, k=20)))
        add_payload = {
            'name': self.list_name_2
        }

        r = self.client.post(url_for('api_wordlist.create_wordlist'), json=add_payload)
        obj = json.loads(r.data)
        self.wordlist2_id = obj['wordlist_id']
        self.addCleanup(cleanupWordlistID, self.client, self.wordlist2_id)

        # create three words, add them to the lists as above.

        self.word1 = "word1_" + ''.join(random.choices(string.ascii_lowercase, k=10))
        self.word2 = "word2_" + ''.join(random.choices(string.ascii_lowercase, k=10))
        self.word3 = "word3_" + ''.join(random.choices(string.ascii_lowercase, k=10))

        add_payload = {
            "word": self.word1,
            "pos_name": self.POSName.ADJECTIVE,
        }
        r = self.client.post(url_for('api_word.add_word'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        self.word1_id = obj['word_id']

        add_payload = {
            "word": self.word2,
            "pos_name": self.POSName.ADJECTIVE,
        }
        r = self.client.post(url_for('api_word.add_word'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        self.word2_id = obj['word_id']

        add_payload = {
            "word": self.word3,
            "pos_name": self.POSName.ADJECTIVE,
        }
        r = self.client.post(url_for('api_word.add_word'), json=add_payload)
        self.assertEqual(201, r.status_code)
        obj = json.loads(r.data)
        self.word3_id = obj['word_id']

        self.addCleanup(cleanupWordID, self.client, self.word1_id)
        self.addCleanup(cleanupWordID, self.client, self.word2_id)
        self.addCleanup(cleanupWordID, self.client, self.word3_id)

        r = self.client.put(url_for('api_wordlist.update_wordlist',
                                    wordlist_id=self.wordlist1_id),
                            json={
                                "word_ids": [self.word1_id, self.word2_id]
                            })
        self.assertEqual(200, r.status_code)

        r = self.client.put(url_for('api_wordlist.update_wordlist',
                                    wordlist_id=self.wordlist2_id),
                            json={
                                "word_ids": [self.word2_id, self.word3_id]
                            })
        self.assertEqual(200, r.status_code)

    # ################################
    # there is no tearDown method (we do have tearDownClass).  addCleanup takes care of housekeeping.
    # ################################

    # do nothing, just make sure that setUp works
    def test_nothing(self):
        pass

    # make sure an invalid payload returns a 400
    def test_garbage_payload(self):
        payload = {
            'bull': 'shit'
        }
        r = self.client.put(url_for('api_wordlist.update_wordlist',
                                    wordlist_id=self.wordlist2_id), json=payload)
        self.assertEqual(400, r.status_code)

    # verify correctness of returned list of word ids.
    def test1(self):
        r = self.client.get(url_for('api_wordlist.get_word_ids_from_wordlists',
                                    wordlist_id=[self.wordlist1_id, self.wordlist2_id]))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        control = [self.word1_id, self.word2_id, self.word3_id]
        test = obj['word_ids']

        self.assertCountEqual(control, test)

    def test2(self):
        # in list 1, give one word two tags, then fetch with both tags.  verify correctness of result.
        payload = [
            {
                'word_id': self.word1_id,
                'tags': ['tag1', 'tag2']
            }
        ]
        r = self.client.post(url_for('api_wordlist_tag.add_tags',
                                     wordlist_id=self.wordlist1_id),
                             json=payload)
        self.assertEqual(201, r.status_code)

        r = self.client.get(url_for('api_wordlist.get_word_ids_from_wordlists',
                                    wordlist_id=[self.wordlist1_id],
                                    tag=['tag1', 'tag2']))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        control = [self.word1_id]
        test = obj['word_ids']
        self.assertCountEqual(control, test)

    def test3(self):
        # correct behavior if fetching by tags with multiple list ids.
        r = self.client.get(url_for('api_wordlist.get_word_ids_from_wordlists',
                                    wordlist_id=[self.wordlist1_id, self.wordlist2_id],
                                    tag=['tag1', 'tag2']))
        self.assertEqual(400, r.status_code)

    def test4(self):
        # fetch whole damn dictionary.
        r = self.client.get(url_for('api_wordlist.get_word_ids_from_wordlists'))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertLess(0, len(obj['word_ids']))
