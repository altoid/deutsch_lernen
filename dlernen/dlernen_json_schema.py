import jsonschema
from referencing import Registry, Resource
from dlernen.json_schema_patterns import STRING_PATTERN, \
    NAME_PATTERN, WORD_PATTERN, ID_PATTERN, MULTILINE_STRING_PATTERN, ATTRIBUTES


#
#
#
#                       hhhhhhh
#                       h:::::h
#                       h:::::h
#                       h:::::h
#                        h::::h hhhhh           eeeeeeeeeeee  yyyyyyy           yyyyyyy
#                        h::::hh:::::hhh      ee::::::::::::ee y:::::y         y:::::y
#                        h::::::::::::::hh   e::::::eeeee:::::eey:::::y       y:::::y
#                        h:::::::hhh::::::h e::::::e     e:::::e y:::::y     y:::::y
#                        h::::::h   h::::::he:::::::eeeee::::::e  y:::::y   y:::::y
#                        h:::::h     h:::::he:::::::::::::::::e    y:::::y y:::::y
#                        h:::::h     h:::::he::::::eeeeeeeeeee      y:::::y:::::y
#                        h:::::h     h:::::he:::::::e                y:::::::::y
#                        h:::::h     h:::::he::::::::e                y:::::::y
#                        h:::::h     h:::::h e::::::::eeeeeeee         y:::::y
#                        h:::::h     h:::::h  ee:::::::::::::e        y:::::y
#                        hhhhhhh     hhhhhhh    eeeeeeeeeeeeee       y:::::y
#                                                                   y:::::y
#                                                                  y:::::y
#                                                                 y:::::y
#                                                                y:::::y
#                                                               yyyyyyy
#
#
# whenever you add/remove a json schema object, you have to do the following:
#
# - modify the registry, which is at the end of this file.
# - add a test case to tests_schema.py
#
#

##########################################################
#
#                   NULL Schema
#
##########################################################

NULL_SCHEMA = {
    # to assist in creating test classes.  a doc with ANY content should not validate against this schema.
    # if we see this error we know we forgot to change the schema when we copy-pasted the test class.
    "type": "null"
}

##########################################################
#
#                   helper schemata
#
##########################################################

DISPLAYABLE_WORD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/displayable_word.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Wordlist Word",
    "description": """
    everything about a wordlist member word that we need to render it in a page.

    this is not used as a payload or as a response, but is referred to by WORDLIST_RESPONSE_SCHEMA.
    """,
    "type": "object",
    "required": [
        "word",
        "word_id",
        "tags",
        "pos_name"
    ],
    "additionalProperties": False,
    "properties": {
        "word": {
            "type": "string"
        },
        "pos_name": {
            "type": "string",
            "pattern": ID_PATTERN,
        },
        "word_id": {
            "type": "integer",
            "minimum": 1
        },
        "article": {
            "type": ["string", "null"]
        },
        "definition": {
            "type": ["string", "null"]
        },
        "tags": {
            # this will always have at least a '' in it.
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "string"
            }
        }
    }
}

ARRAY_DISPLAYABLE_WORD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/array_displayable_word.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Displayable Word",
    "description": "array of DISPLAYABLE_WORD",
    "type": "array",
    "items": {
        "$ref": DISPLAYABLE_WORD_SCHEMA["$id"]
    }
}

##########################################################
#
#                   Payloads
#
##########################################################

RELATION_PAYLOAD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/relation_payload.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "payload for creating/updating a relation",
    "description": """
    payload for creating/updating a relation
    """,
    "type": "object",
    "required": [
        # none of these is required.  creating a relation with an empty payload is ok.  we will have
        # a relation with an id but no content.
        # "word_ids",
        # "notes",
        # "description"
    ],
    "additionalProperties": False,
    "properties": {
        "word_ids": {
            "type": "array",
            "items": {
                "type": "integer"
            }
        },
        "notes": {
            "type": ["string", 'null']
        },
        "description": {
            "type": ["string", 'null']
        }
    }
}

WORD_ATTRIBUTE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/word_attribute.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Schema for word attributes in a payload",
    "description": """describes the structure of word attributes in an add or update
    payload.  this is not intended to be used by itself in requests, it just describes the
    structure of word attributes common to both word add and update payloads.
    """,
    "type": "object",
    "required": [
        "attrkey"
        # attrvalue is not required.  if not provided, the attribute is deleted.
    ],
    "properties": {
        "attrkey": {
            "type": "string",
            "pattern": ID_PATTERN
        },
        "attrvalue": {
            "type": "string",
            "pattern": STRING_PATTERN
        }
    }
}

WORD_ATTRIBUTE_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/word_attribute_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Word Attributes for Responses",
    "description": """
    describes the structure of a single word attribute in a response object.
    this is not intended to be used by itself in responses, it just describes the
    structure of word attributes common to various response types where individual words are returned,
    e.g. WORD_RESPONSE_SCHEMA, QUIZ_RESPONSE_SCHEMA
    """,

    "type": "object",
    "required": [
        "attrkey",
        "sort_order",
        "attrvalue"
    ],
    "additionalProperties": False,
    "properties": {
        "attrkey": {
            "type": "string",
            "pattern": ID_PATTERN
        },
        "sort_order": {
            "type": "integer",
        },
        "attrvalue": {
            "type": ["string", "null"],
            "pattern": STRING_PATTERN
        },
    }
}

WORD_ADD_PAYLOAD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/word_add_payload.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Payload for add word",
    "description": "Payload for add word",
    "type": "object",
    "required": [
        "word",
        "pos_name"
    ],
    "additionalProperties": False,
    "properties": {
        "word": {
            "type": "string",
            "pattern": WORD_PATTERN
        },
        "pos_name": {
            "type": "string",
            "pattern": ID_PATTERN
        },
        "notes": {
            "type": ["string", 'null']
        },
        ATTRIBUTES: {
            "type": "array",
            "items": {
                "$ref": WORD_ATTRIBUTE_SCHEMA["$id"]
            }
        }
    }
}

WORD_UPDATE_PAYLOAD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/word_update_payload.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Payload for update word",
    "description": "Payload for update word",
    "type": "object",
    "required": [
        # no required properties.
    ],
    "additionalProperties": False,
    "properties": {
        "word": {
            # not required, but if present, we are making a spelling change
            "type": "string",
            "pattern": WORD_PATTERN
        },
        "notes": {
            "type": ["string", 'null']
        },
        ATTRIBUTES: {
            "type": "array",
            "items": {
                "$ref": WORD_ATTRIBUTE_SCHEMA["$id"]
            }
        }
    }
}

WORDLIST_PAYLOAD_SCHEMA = {
    # can be used for add or update of a list.
    "$id": "https://deutsch-lernen.doug/schemas/wordlist_payload.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Payload for creating/updating wordlist",
    "description": "Payload for creating/updating wordlist",
    "required": [
        # haha, none are required.  string values must be at least 1 char if provided.
        # for creating a word list a name is of course required, but we will check that
        # in code, not here.
        #
        # we permit payloads with no name so that we can update a given list without having to specify a name.
        #
        # at most one of sqlcode/word_ids is permitted; can't specify both.
    ],
    "additionalProperties": False,
    "type": "object",
    "properties": {
        "name": {
            "type": "string",
            "pattern": NAME_PATTERN
        },
        "citation": {
            "type": ["string", "null"],
            "pattern": STRING_PATTERN
        },
        "notes": {
            "type": ["string", 'null']
        },
        "sqlcode": {
            "type": ["string", "null"],
            "pattern": MULTILINE_STRING_PATTERN
        },
        "word_ids": {
            "type": "array",
            "items": {
                "type": "integer"
            }
        }
    },
    # this forces the mutual exclusivity of sqlcode and word_ids.
    "dependentSchemas": {
        "sqlcode": {
            "not": {"required": ["word_ids"]}
        },
        "word_ids": {
            "not": {"required": ["sqlcode"]}
        }
    }
}

# wordlist contents are notes and a list of word ids.

WORDLISTS_DELETE_PAYLOAD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/wordlists_delete_payload.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "WORDLISTS_DELETE_PAYLOAD_SCHEMA",
    "description": "Payload for deleting multiple wordlists",
    "type": "array",
    "additionalProperties": False,
    "items": {
        "type": "integer"
    }
}

WORDLIST_TAG_PAYLOAD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/wordlist_tag_payload.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Payload for add/delete tags",
    "description": """
    payload for adding/deleting multiple tags for a word in a wordlist.
    wordlist_id must be in the url; it isn't here.
    """,
    "type": "array",
    "minItems": 0,
    "items": {
        "type": "object",
        "required": [
            "word_id",
            "tags"
        ],
        "properties": {
            "word_id": {
                "type": "integer",
                "minimum": 1
            },
            "tags": {
                "type": "array",
                "minItems": 0,
                "items": {
                    "type": "string",
                    "pattern": WORD_PATTERN
                }
            }
        }
    }
}

##########################################################
#
#                   Responses
#
##########################################################

POS_STRUCTURE_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/pos_structure_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Part-of-Speech Structure",
    "description": """
    attributes for each part of speech, along with their sort ordering
    """,
    "type": "array",
    "items": {
        "type": "object",
        "required": [
            "pos_name",
            "pos_id",
            "attributes",
            "word",
            "word_id"
        ],
        "anyOf": [
            {"$ref": "#/$defs/word_info_null"},
            {"$ref": "#/$defs/word_info_not_null"},
        ],
    },

    "$defs": {
        "word_info_null": {
            "properties": {
                "pos_name": {
                    "type": "string",
                    "pattern": ID_PATTERN,
                },
                "pos_id": {
                    "type": "integer",
                    "minimum": 0
                },
                "word": {
                    "type": "null",
                },
                "word_id": {
                    "type": "null",
                },
                "attributes": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "required": [
                            "attrkey",
                            "sort_order",
                            "attrvalue"
                        ],

                        "anyOf": [
                            # attrvalue has to be null if the word info is null.
                            {"$ref": "#/$attr_defs/attr_properties_null"},
                        ]
                    }
                }
            }
        },
        "word_info_not_null": {
            "properties": {
                "pos_name": {
                    "type": "string",
                    "pattern": ID_PATTERN,
                },
                "pos_id": {
                    "type": "integer",
                    "minimum": 0
                },
                "word": {
                    "type": "string"
                },
                "word_id": {
                    "type": "integer",
                    "minimum": 0
                },
                "attributes": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "required": [
                            "attrkey",
                            "sort_order",
                            "attrvalue"
                        ],

                        "anyOf": [
                            {"$ref": "#/$attr_defs/attr_properties"},
                        ]
                    }
                }
            }
        }
    },

    "$attr_defs": {
        "attr_properties_null": {
            "properties": {
                "attrkey": {
                    "type": "string"
                },
                "sort_order": {
                    "type": "integer",
                    "minimum": 0
                },
                "attrvalue": {
                    "type": "null"
                }
            }
        },
        "attr_properties": {
            "properties": {
                "attrkey": {
                    "type": "string"
                },
                "sort_order": {
                    "type": "integer",
                    "minimum": 0
                },
                "attrvalue": {
                    "type": ["string", "null"]
                }
            }
        }
    }
}

PREFIX_VERB_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/prefix_verb_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Prefix Verb Response",
    "description": """
    id info for a verb that has a prefix
    """,
    "type": "object",
    "required": [
        "grundverb_word_id",
        "word_id",
        "prefix_word_id",  # required but might be null
        "prefix",  # required and cannot be null
        "prefix_pos_name"
    ],
    "additionalProperties": False,
    "properties": {
        "grundverb_word_id": {
            "type": "integer",
            "minimum": 1
        },
        "word_id": {
            "type": "integer",
            "minimum": 1
        },
        "prefix_word_id": {
            "type": ["integer", "null"],
            "minimum": 1
        },
        "prefix": {
            "type": "string",
            "pattern": WORD_PATTERN
        },
        "prefix_pos_name": {
            "type": "string",
            "pattern": ID_PATTERN
        }
    }
}

ARRAY_PREFIX_VERB_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/array_prefix_verb_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Array of Prefix Verb Response",
    "description": "array of PREFIX_VERB_RESPONSE_SCHEMA",
    "type": "array",
    "items": {
        "$ref": PREFIX_VERB_RESPONSE_SCHEMA["$id"]
    }
}

QUIZ_ANSWER_PAYLOAD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/quiz_answer_payload_2.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Quiz Data List",
    "description": "payload for posting a quiz answer",
    "type": "object",
    "required": [
        "word_id",
        "attrkey",
        "correct"
    ],
    "additionalProperties": False,
    "properties": {
        "word_id": {
            "type": "integer",
            "minimum": 1
        },
        "correct": {
            "type": "boolean"
        },
        "attrkey": {
            "type": "string",
            "pattern": ID_PATTERN
        }
    }
}

ARRAY_QUIZ_ANSWER_PAYLOAD_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/array_quiz_answer_payload_2.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Array of QUIZ_ANSWER_PAYLOAD_SCHEMA",
    "description": "array of QUIZ_ANSWER_PAYLOAD_SCHEMA",
    "type": "array",
    "items": {
        "$ref": QUIZ_ANSWER_PAYLOAD_SCHEMA["$id"]
    }
}

QUIZ_REPORT_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/quiz_report_response_2.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Quiz Report",
    "description": """
    spec for a report for a quiz
    """,
    "type": "object",
    "required": [
        "quiz_key",
        "wordlist_id",
        "words",
    ],
    "additionalProperties": False,
    "properties": {
        "wordlist_id": {
            "type": "integer",
            "minimum": 1
        },
        "quiz_key": {
            "type": "string",
        },
        "words": {
            "type": "array",  # 0-length is ok
            "items": {
                'type': 'object',
                "required": [
                    'word',
                    'word_id',
                    'attributes'
                ],
                "additionalProperties": False,
                "properties": {
                    'word': {
                        'type': 'string',
                        'pattern': WORD_PATTERN
                    },
                    'word_id': {
                        'type': 'integer',
                        'minimum': 1
                    },
                    'attributes': {
                        'type': 'array',
                        'minItems': 1,
                        "items": {
                            "type": "object",
                            "required": [
                                "attrkey",
                                'sort_order',
                                "correct_count",
                                "presentation_count",
                                "raw_score",
                                "last_presentation"
                            ],
                            "additionalProperties": False,
                            "properties": {
                                "attrkey": {
                                    "type": "string",
                                    'pattern': ID_PATTERN
                                },
                                "sort_order": {
                                    "type": "integer"
                                },
                                "correct_count": {
                                    "type": "integer",
                                    "minimum": 0
                                },
                                "presentation_count": {
                                    "type": "integer",
                                    "minimum": 0
                                },
                                "raw_score": {
                                    "type": "number",
                                },
                                "last_presentation": {
                                    "type": "string"
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

QUIZ_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/quiz_response_2.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Gives candidate word ids and attributes for a quiz",
    "description": """
    Gives candidate word ids and attributes for a quiz.
    """,
    "type": "object",
    "required": [
        # "article",    # shows up occasionally
        "word",
        "quiz_key",
        "word_id",
        "pos_name",
        ATTRIBUTES
    ],
    "properties": {
        "article": {  # not a required property
            "type": "string",
            "pattern": WORD_PATTERN
        },
        "irregular_verb": {  # not a required property
            "type": "boolean"
        },
        "word": {
            "type": "string",
            "pattern": WORD_PATTERN
        },
        "pos_name": {
            "type": "string",
            "pattern": ID_PATTERN
        },
        "word_id": {
            "type": "integer",
            "minimum": 1
        },
        "quiz_key": {
            "type": "string",
            "pattern": ID_PATTERN
        },
        ATTRIBUTES: {
            "type": "array",
            "minItems": 1,
            "items": {
                "$ref": WORD_ATTRIBUTE_RESPONSE_SCHEMA["$id"]
            }
        }
    }
}

ARRAY_QUIZ_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/array_quiz_response_2.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Array of QUIZ_RESPONSE_SCHEMA",
    "description": "array of QUIZ_RESPONSE_SCHEMA",
    "type": "array",
    "items": {
        "$ref": QUIZ_RESPONSE_SCHEMA["$id"]
    }
}

RELATION_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/relation_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Response for get relation",
    "description": """
    response for GET relation.
    
    note that the WORDLIST_WORD_SCHEMA has tags in it.  relations and tags have nothing to do with each other.
    oh well.  in a response that will simply not be populated.  it was either do it that way or replicate that
    structure here without the tags.
    """,
    "type": "object",
    "required": [
        "relation_id",
        "words",
        "notes",
        "description"
    ],
    "properties": {
        "relation_id": {
            "type": "integer",
            "minimum": 1,
        },
        "words": {
            "type": "array",
            "items": {
                "$ref": DISPLAYABLE_WORD_SCHEMA["$id"],
            }
        },
        "notes": {
            "type": ["string", 'null']
        },
        "description": {
            "type": ["string", 'null']
        }
    }
}

ARRAY_RELATION_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/array_relation_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Response for get relation",
    "description": """
    response for GET relation.
    """,
    "type": "array",
    "items": {
        "$ref": RELATION_RESPONSE_SCHEMA["$id"]
    }
}

WORD_TAG_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/word_tag_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Wordlist",
    "description": """
    list of tags for a wordlist_id/word_id
    """,
    "type": "object",
    "required": [
        # "word_id",   # not required
        "wordlist_id",
        "tags"
    ],
    "properties": {
        "wordlist_id": {
            "type": "integer",
        },
        "word_id": {
            "type": "integer",
        },
        "tags": {
            # in the WORD_TAG_PAYLOAD_SCHEMA, we require the tags to adhere to WORD_PATTERN.  we don't do that here,
            # which allows returned tags to be empty strings.  that's okay, because we will return '' here in a
            # singleton array if a word has no tag.
            "type": "array",
            "items": {
                "type": "string"
            }
        }
    }
}

WORDLIST_METADATA_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/wordlist_metadata_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Wordlist Metadata",
    "description": """
    wordlist metadata is all the info about a list except its contents.
    """,
    "type": "object",
    "required": [
        "wordlist_id",
        "name",
        "sqlcode",
        "citation",
        "list_type",
        "count",
    ],
    "properties": {
        "wordlist_id": {
            "type": "integer",
            "minimum": 1
        },
        "count": {
            "type": "integer"
        },
        "name": {
            "type": "string"
        },
        "sqlcode": {
            "type": ["string", "null"]
        },
        "citation": {
            "type": ["string", "null"]
        },
        "list_type": {
            "type": "string",
            "enum": [
                "smart",
                "standard",
                "empty"  # no code or words
            ]
        }
    }
}

ARRAY_WORDLIST_METADATA_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/array_wordlist_metadata_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Array of Wordlist Metadata Objects",
    "description": """
    response for GET relation.
    """,
    "type": "array",
    "items": {
        "$ref": WORDLIST_METADATA_RESPONSE_SCHEMA["$id"]
    }
}

WORDLIST_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/wordlist_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Wordlist",
    "description": """
    used for the response to GET /api/wordlist/<int:wordlist_id>, which is implemented in __get_wordlist().
    fully specifies a single word list.  defines the json documents that are returned when we do a get 
    request on a wordlist_id.  we get everything:
    - word list metadata
    - the notes
    - list type (smart, standard, empty)
    - all the words.
    note that we do not return the sqlcode if the list is a smart list.  we return the words fetched
    by the sql code.  which is the point of a smart list.
    
    when the list is a standard list, the tags[] for each word will be nonempty.  if the word is untagged, 
    then the tags[] will have the empty string as its sole element.
    
    when the list is a smart list, the tags[] for each word will be empty.
    """,
    "type": "object",
    "required": [
        "name",
        "wordlist_id",
        "list_type",
        "citation",
        "words",
        "notes",
        "source_is_url"
    ],
    "properties": {
        "name": {
            "type": "string"
        },
        "wordlist_id": {
            "type": "integer",
            "minimum": 1
        },
        "list_type": {
            "type": "string",
            "enum": [
                "smart",
                "standard",
                "empty"  # no code or words
            ]
        },
        "citation": {
            "type": ["string", "null"]
        },
        "notes": {
            "type": ["string", "null"]
        },
        "source_is_url": {
            "type": "boolean"
        },
        "words": {
            "type": "array",
            "items": {
                "$ref": DISPLAYABLE_WORD_SCHEMA["$id"],
            }
        }
    }
}

WORD_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/word_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Single Word Response",
    "description": """
    returned by api_word.get_word_by_id.
    """,
    "type": "object",
    "required": ["word", "word_id", "pos_name", "attributes", "notes"],
    "properties": {
        "word": {
            "type": "string"
        },
        "word_id": {
            "type": "integer",
            "minimum": 1
        },
        "pos_name": {
            "type": "string",
            "pattern": ID_PATTERN
        },
        "notes": {
            "type": ["string", "null"]
        },
        ATTRIBUTES: {
            "type": "array",
            "items": {
                "$ref": WORD_ATTRIBUTE_RESPONSE_SCHEMA["$id"]
            }
        }
    }
}

ARRAY_WORD_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/array_word_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Word",
    "description": "list of words with attributes",
    "type": "array",
    "items": {
        "$ref": WORD_RESPONSE_SCHEMA["$id"]
    }
}

MEMBER_WORDLIST_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/member_wordlist_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Member Wordlist Schema",
    "description": """
    information on a wordlist that a word_id is a member of.
    """,
    "type": "object",
    "required": [
        "word_id",
        "member_wordlists"
    ],
    "additionalProperties": False,
    "properties": {
        "word_id": {
            "type": "integer",
        },
        "member_wordlists": {
            "type": "array",
            "items": {
                "type": "object",
                "required": [
                    "name",
                    "wordlist_id",
                    "list_type",
                    "tags"
                ],
                "additionalProperties": False,
                "properties": {
                    "name": {
                        "type": "string",
                        "pattern": NAME_PATTERN,
                    },
                    "wordlist_id": {
                        "type": "integer",
                    },
                    "list_type": {
                        "type": "string",
                        "enum": [
                            "smart",
                            "standard",
                            "empty"  # no code or words
                        ]
                    },
                    "tags": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        }
                    }
                }
            }
        }
    }
}

ARRAY_MEMBER_WORDLIST_RESPONSE_SCHEMA = {
    "$id": "https://deutsch-lernen.doug/schemas/array_member_wordlist_response.json",
    "$schema": jsonschema.Draft202012Validator.META_SCHEMA["$id"],
    "title": "Array of Member Wordlist Response",
    "description": "list of member wordlist response objects",
    "type": "array",
    "items": {
        "$ref": MEMBER_WORDLIST_RESPONSE_SCHEMA["$id"]
    }
}

ALL_SCHEMAS = [
    ARRAY_PREFIX_VERB_RESPONSE_SCHEMA,
    ARRAY_QUIZ_ANSWER_PAYLOAD_SCHEMA,
    ARRAY_QUIZ_RESPONSE_SCHEMA,
    ARRAY_RELATION_RESPONSE_SCHEMA,
    ARRAY_WORDLIST_METADATA_RESPONSE_SCHEMA,
    ARRAY_WORD_RESPONSE_SCHEMA,
    DISPLAYABLE_WORD_SCHEMA,
    POS_STRUCTURE_RESPONSE_SCHEMA,
    PREFIX_VERB_RESPONSE_SCHEMA,
    QUIZ_ANSWER_PAYLOAD_SCHEMA,
    QUIZ_REPORT_RESPONSE_SCHEMA,
    QUIZ_RESPONSE_SCHEMA,
    RELATION_PAYLOAD_SCHEMA,
    RELATION_RESPONSE_SCHEMA,
    WORDLISTS_DELETE_PAYLOAD_SCHEMA,
    WORDLIST_METADATA_RESPONSE_SCHEMA,
    WORDLIST_PAYLOAD_SCHEMA,
    WORDLIST_RESPONSE_SCHEMA,
    WORDLIST_TAG_PAYLOAD_SCHEMA,
    WORD_ADD_PAYLOAD_SCHEMA,
    WORD_ATTRIBUTE_RESPONSE_SCHEMA,
    WORD_ATTRIBUTE_SCHEMA,
    WORD_RESPONSE_SCHEMA,
    WORD_TAG_RESPONSE_SCHEMA,
    WORD_UPDATE_PAYLOAD_SCHEMA,
    MEMBER_WORDLIST_RESPONSE_SCHEMA,
    ARRAY_MEMBER_WORDLIST_RESPONSE_SCHEMA,
]

# build the registry ONCE at module level
registry = Registry().with_resources([
    (schema["$id"], Resource.from_contents(schema)) for schema in ALL_SCHEMAS
])


def get_validator(schema_dict):
    """Utility to get a validator with the pre-built registry."""
    from jsonschema.validators import validator_for
    cls = validator_for(schema_dict)
    return cls(schema_dict, registry=registry)
