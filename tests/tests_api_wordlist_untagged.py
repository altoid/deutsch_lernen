import unittest
from dlernen import create_app
from flask import url_for
import json
import random
import string
from pprint import pprint


#
# make sure that the wordlist api is well-behaved with tagged and untagged words.  this module was created
# to accommodate the new GET /api/wordlist/<id>/untagged endpoint.
#


def cleanupWordID(client, word_id):
    client.delete(url_for('api_word.delete_word', word_id=word_id))


def cleanupWordlistID(client, wordlist_id):
    client.delete(url_for('api_wordlist.delete_wordlist', wordlist_id=wordlist_id))


class TestAPIWordlistUntagged(unittest.TestCase):
    # base class for all the other test cases.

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

        cls.client = cls.app.test_client()
        cls.POSName = cls.app.extensions.get('POSName')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()

    @classmethod
    def tearDownClass(cls):
        cls.app_context.pop()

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

    def assignWordAndTags(self, wordlist_id, word_id, tags):
        payload = {
            'word_ids': [
                word_id
            ]
        }

        r = self.client.put(url_for('api_wordlist.update_wordlist', wordlist_id=wordlist_id), json=payload)
        self.assertEqual(200, r.status_code)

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


#
# all of the derived classes below test the following calls for word lists with different tagging conditions:
#
# get all words for wordlist:  GET /api/wordlist/<wordlist_id>
# get words by tag:            GET /api/wordlist/<wordlist_id>?tag=a&tag=b
# get untagged words only:     GET /api/wordlist/<wordlist_id>/untagged
#


class TestAPIWordlistUntaggedEmpty(TestAPIWordlistUntagged):
    def setUp(self):
        _, self.wordlist_id = self.createWordlist()

    # do nothing, just make sure that setUp works
    def test_nothing(self):
        pass

    def test_getall(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('empty', obj['list_type'])
        self.assertEqual(0, len(obj['words']))

    def test_gettags(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist',
                                    wordlist_id=self.wordlist_id,
                                    tag=['tag1', 'tag2']))

        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('empty', obj['list_type'])
        self.assertEqual(0, len(obj['words']))

    def test_getuntagged(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist_untagged',
                                    wordlist_id=self.wordlist_id))

        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('empty', obj['list_type'])
        self.assertEqual(0, len(obj['words']))


class TestAPIWordlistUntaggedOneTagged(TestAPIWordlistUntagged):
    def setUp(self):
        _, self.wordlist_id = self.createWordlist()
        _, self.word_id = self.createWord()
        self.tags = ['tag1']
        self.assignWordAndTags(self.wordlist_id, self.word_id, self.tags)

    # do nothing, just make sure that setUp works
    def test_nothing(self):
        pass

    def test_getall(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('standard', obj['list_type'])
        self.assertEqual(1, len(obj['words']))

    def test_gettags(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist',
                                    wordlist_id=self.wordlist_id,
                                    tag=self.tags))

        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('standard', obj['list_type'])
        self.assertEqual(1, len(obj['words']))

    def test_getuntagged(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist_untagged',
                                    wordlist_id=self.wordlist_id))

        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('empty', obj['list_type'])
        self.assertEqual(0, len(obj['words']))


class TestAPIWordlistUntaggedOneUntagged(TestAPIWordlistUntagged):
    def setUp(self):
        _, self.wordlist_id = self.createWordlist()
        _, self.word_id = self.createWord()

        self.assignWordAndTags(self.wordlist_id, self.word_id, [])

    # do nothing, just make sure that setUp works
    def test_nothing(self):
        pass

    def test_getall(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('standard', obj['list_type'])
        self.assertEqual(1, len(obj['words']))

    def test_gettags(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist',
                                    wordlist_id=self.wordlist_id,
                                    tag=['tag1', 'tag2']))

        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('empty', obj['list_type'])
        self.assertEqual(0, len(obj['words']))

    def test_getuntagged(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist_untagged',
                                    wordlist_id=self.wordlist_id))

        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('standard', obj['list_type'])
        self.assertEqual(1, len(obj['words']))


class TestAPIWordlistUntaggedOneOfEach(TestAPIWordlistUntagged):
    def setUp(self):
        _, self.wordlist_id = self.createWordlist()
        self.word1, self.word1_id = self.createWord()
        self.word2, self.word2_id = self.createWord()

        self.tags = ['tag1']

        self.assignWordAndTags(self.wordlist_id, self.word1_id, [])
        self.assignWordAndTags(self.wordlist_id, self.word2_id, self.tags)

    # do nothing, just make sure that setUp works
    def test_nothing(self):
        pass

    def test_getall(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist', wordlist_id=self.wordlist_id))
        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('standard', obj['list_type'])
        self.assertEqual(2, len(obj['words']))

    def test_gettags(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist',
                                    wordlist_id=self.wordlist_id,
                                    tag=self.tags))

        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('standard', obj['list_type'])
        self.assertEqual(1, len(obj['words']))
        self.assertEqual(self.word2_id, obj['words'][0]['word_id'])

    def test_getuntagged(self):
        r = self.client.get(url_for('api_wordlist.get_wordlist_untagged',
                                    wordlist_id=self.wordlist_id))

        self.assertEqual(200, r.status_code)
        obj = json.loads(r.data)

        self.assertEqual('standard', obj['list_type'])
        self.assertEqual(1, len(obj['words']))
        self.assertEqual(self.word1_id, obj['words'][0]['word_id'])


