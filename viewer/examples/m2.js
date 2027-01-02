window.CRASHLSM_M2 = {
  "crash": {
    "after": 9,
    "files": {
      "MANIFEST": {
        "file_id": 1,
        "in_dir": "L",
        "sectors": [
          "D"
        ],
        "size": 57,
        "size_state": "D"
      },
      "wal-000001": {
        "file_id": 0,
        "in_dir": "D",
        "sectors": [
          "D"
        ],
        "size": 30,
        "size_state": "D"
      }
    },
    "lost_files": {
      "MANIFEST": {
        "file_id": 1,
        "in_dir": "L",
        "sectors": [
          "D"
        ],
        "size": 57,
        "size_state": "D"
      },
      "wal-000001": {
        "file_id": 0,
        "in_dir": "D",
        "sectors": [
          "D"
        ],
        "size": 30,
        "size_state": "D"
      }
    },
    "not_persisted": [
      "name[file=-1,index=-1]=0"
    ],
    "persisted": []
  },
  "meta": {
    "bug": "M2",
    "choice": "name[-1]=0",
    "crash_point": 9,
    "engine": "planted M2",
    "model": "posix-weak",
    "seed": 0,
    "trace_hash": "f7e4623431f799163169ebd46775a9de64e786b97126d7348f078bde5db7f4cf",
    "workload_seed": 0
  },
  "operations": [
    {
      "acked": false,
      "kind": "open",
      "n": 0,
      "trace": [
        0,
        7
      ]
    },
    {
      "acked": true,
      "key": "k3",
      "kind": "put",
      "n": 1,
      "sync": true,
      "trace": [
        7,
        9
      ],
      "value": "v0-"
    },
    {
      "acked": false,
      "key": "k2",
      "kind": "put",
      "n": 2,
      "sync": false,
      "trace": [
        9,
        10
      ],
      "value": "v1-"
    },
    {
      "acked": false,
      "key": "k1",
      "kind": "put",
      "n": 3,
      "sync": false,
      "trace": [
        10,
        11
      ],
      "value": "v2-"
    },
    {
      "acked": false,
      "key": "k2",
      "kind": "put",
      "n": 4,
      "sync": false,
      "trace": [
        11,
        12
      ],
      "value": "v3-"
    },
    {
      "acked": true,
      "key": "k1",
      "kind": "put",
      "n": 5,
      "sync": true,
      "trace": [
        12,
        14
      ],
      "value": "v4-"
    },
    {
      "acked": false,
      "key": "k2",
      "kind": "put",
      "n": 6,
      "sync": false,
      "trace": [
        14,
        15
      ],
      "value": "v5-"
    },
    {
      "acked": false,
      "kind": "flush",
      "n": 7,
      "trace": [
        15,
        26
      ]
    },
    {
      "acked": false,
      "key": "k1",
      "kind": "put",
      "n": 8,
      "sync": false,
      "trace": [
        26,
        27
      ],
      "value": "v6-"
    },
    {
      "acked": true,
      "key": "k2",
      "kind": "put",
      "n": 9,
      "sync": true,
      "trace": [
        27,
        29
      ],
      "value": "v7-"
    },
    {
      "acked": false,
      "key": "k0",
      "kind": "put",
      "n": 10,
      "sync": false,
      "trace": [
        29,
        30
      ],
      "value": "v8-"
    },
    {
      "acked": false,
      "key": "k0",
      "kind": "put",
      "n": 11,
      "sync": false,
      "trace": [
        30,
        31
      ],
      "value": "v9-"
    },
    {
      "acked": false,
      "key": "k2",
      "kind": "put",
      "n": 12,
      "sync": false,
      "trace": [
        31,
        32
      ],
      "value": "v10-"
    },
    {
      "acked": false,
      "kind": "flush",
      "n": 13,
      "trace": [
        32,
        43
      ]
    },
    {
      "acked": true,
      "key": "k1",
      "kind": "put",
      "n": 14,
      "sync": true,
      "trace": [
        43,
        45
      ],
      "value": "v11-"
    }
  ],
  "states": [
    {
      "after": 0,
      "files": {}
    },
    {
      "after": 1,
      "files": {
        "wal-000001": {
          "file_id": 0,
          "in_dir": "M",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 2,
      "files": {
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 3,
      "files": {
        "MANIFEST.tmp": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 4,
      "files": {
        "MANIFEST.tmp": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "M"
          ],
          "size": 57,
          "size_state": "M"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 5,
      "files": {
        "MANIFEST.tmp": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 6,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 7,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 8,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 30,
          "size_state": "M"
        }
      }
    },
    {
      "after": 9,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 30,
          "size_state": "D"
        }
      }
    },
    {
      "after": 10,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 60,
          "size_state": "M"
        }
      }
    },
    {
      "after": 11,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 90,
          "size_state": "M"
        }
      }
    },
    {
      "after": 12,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 120,
          "size_state": "M"
        }
      }
    },
    {
      "after": 13,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 150,
          "size_state": "M"
        }
      }
    },
    {
      "after": 14,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 150,
          "size_state": "D"
        }
      }
    },
    {
      "after": 15,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        }
      }
    },
    {
      "after": 16,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "M",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        }
      }
    },
    {
      "after": 17,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "M",
          "sectors": [
            "M"
          ],
          "size": 77,
          "size_state": "M"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        }
      }
    },
    {
      "after": 18,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        }
      }
    },
    {
      "after": 19,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        }
      }
    },
    {
      "after": 20,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "M",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 21,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 22,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "MANIFEST.tmp": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 23,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "MANIFEST.tmp": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "M"
          ],
          "size": 58,
          "size_state": "M"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 24,
      "files": {
        "MANIFEST": {
          "file_id": 1,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 57,
          "size_state": "D"
        },
        "MANIFEST.tmp": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 25,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 26,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 27,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 30,
          "size_state": "M"
        }
      }
    },
    {
      "after": 28,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 60,
          "size_state": "M"
        }
      }
    },
    {
      "after": 29,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 60,
          "size_state": "D"
        }
      }
    },
    {
      "after": 30,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 90,
          "size_state": "M"
        }
      }
    },
    {
      "after": 31,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 120,
          "size_state": "M"
        }
      }
    },
    {
      "after": 32,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        }
      }
    },
    {
      "after": 33,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "M",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        }
      }
    },
    {
      "after": 34,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "M",
          "sectors": [
            "M"
          ],
          "size": 78,
          "size_state": "M"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        }
      }
    },
    {
      "after": 35,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000001": {
          "file_id": 0,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 180,
          "size_state": "M"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        }
      }
    },
    {
      "after": 36,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        }
      }
    },
    {
      "after": 37,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "M",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 38,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 39,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "MANIFEST.tmp": {
          "file_id": 7,
          "in_dir": "M",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 40,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "MANIFEST.tmp": {
          "file_id": 7,
          "in_dir": "M",
          "sectors": [
            "M"
          ],
          "size": 61,
          "size_state": "M"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 41,
      "files": {
        "MANIFEST": {
          "file_id": 4,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 58,
          "size_state": "D"
        },
        "MANIFEST.tmp": {
          "file_id": 7,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 61,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 42,
      "files": {
        "MANIFEST": {
          "file_id": 7,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 61,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 43,
      "files": {
        "MANIFEST": {
          "file_id": 7,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 61,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "D",
          "sectors": [],
          "size": 0,
          "size_state": "D"
        }
      }
    },
    {
      "after": 44,
      "files": {
        "MANIFEST": {
          "file_id": 7,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 61,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 31,
          "size_state": "M"
        }
      }
    },
    {
      "after": 45,
      "files": {
        "MANIFEST": {
          "file_id": 7,
          "in_dir": "M",
          "sectors": [
            "D"
          ],
          "size": 61,
          "size_state": "D"
        },
        "sst-000002.sst": {
          "file_id": 2,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 77,
          "size_state": "D"
        },
        "sst-000004.sst": {
          "file_id": 5,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 78,
          "size_state": "D"
        },
        "wal-000003": {
          "file_id": 3,
          "in_dir": "D",
          "sectors": [
            "M"
          ],
          "size": 151,
          "size_state": "M"
        },
        "wal-000005": {
          "file_id": 6,
          "in_dir": "D",
          "sectors": [
            "D"
          ],
          "size": 31,
          "size_state": "D"
        }
      }
    }
  ],
  "trace": [
    {
      "file": "wal-000001",
      "i": 0,
      "op": "create"
    },
    {
      "i": 1,
      "op": "fsync_dir"
    },
    {
      "file": "MANIFEST.tmp",
      "i": 2,
      "op": "create"
    },
    {
      "bytes": 57,
      "file": "MANIFEST.tmp",
      "i": 3,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "MANIFEST.tmp",
      "i": 4,
      "op": "fsync"
    },
    {
      "dst": "MANIFEST",
      "i": 5,
      "op": "rename",
      "src": "MANIFEST.tmp"
    },
    {
      "file": "wal-000001",
      "i": 6,
      "op": "fsync"
    },
    {
      "bytes": 30,
      "file": "wal-000001",
      "i": 7,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "wal-000001",
      "i": 8,
      "op": "fsync"
    },
    {
      "bytes": 30,
      "file": "wal-000001",
      "i": 9,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "bytes": 30,
      "file": "wal-000001",
      "i": 10,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "bytes": 30,
      "file": "wal-000001",
      "i": 11,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "bytes": 30,
      "file": "wal-000001",
      "i": 12,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "wal-000001",
      "i": 13,
      "op": "fsync"
    },
    {
      "bytes": 30,
      "file": "wal-000001",
      "i": 14,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "sst-000002.sst",
      "i": 15,
      "op": "create"
    },
    {
      "bytes": 77,
      "file": "sst-000002.sst",
      "i": 16,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "sst-000002.sst",
      "i": 17,
      "op": "fsync"
    },
    {
      "i": 18,
      "op": "fsync_dir"
    },
    {
      "file": "wal-000003",
      "i": 19,
      "op": "create"
    },
    {
      "i": 20,
      "op": "fsync_dir"
    },
    {
      "file": "MANIFEST.tmp",
      "i": 21,
      "op": "create"
    },
    {
      "bytes": 58,
      "file": "MANIFEST.tmp",
      "i": 22,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "MANIFEST.tmp",
      "i": 23,
      "op": "fsync"
    },
    {
      "dst": "MANIFEST",
      "i": 24,
      "op": "rename",
      "src": "MANIFEST.tmp"
    },
    {
      "file": "wal-000001",
      "i": 25,
      "op": "unlink"
    },
    {
      "bytes": 30,
      "file": "wal-000003",
      "i": 26,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "bytes": 30,
      "file": "wal-000003",
      "i": 27,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "wal-000003",
      "i": 28,
      "op": "fsync"
    },
    {
      "bytes": 30,
      "file": "wal-000003",
      "i": 29,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "bytes": 30,
      "file": "wal-000003",
      "i": 30,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "bytes": 31,
      "file": "wal-000003",
      "i": 31,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "sst-000004.sst",
      "i": 32,
      "op": "create"
    },
    {
      "bytes": 78,
      "file": "sst-000004.sst",
      "i": 33,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "sst-000004.sst",
      "i": 34,
      "op": "fsync"
    },
    {
      "i": 35,
      "op": "fsync_dir"
    },
    {
      "file": "wal-000005",
      "i": 36,
      "op": "create"
    },
    {
      "i": 37,
      "op": "fsync_dir"
    },
    {
      "file": "MANIFEST.tmp",
      "i": 38,
      "op": "create"
    },
    {
      "bytes": 61,
      "file": "MANIFEST.tmp",
      "i": 39,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "MANIFEST.tmp",
      "i": 40,
      "op": "fsync"
    },
    {
      "dst": "MANIFEST",
      "i": 41,
      "op": "rename",
      "src": "MANIFEST.tmp"
    },
    {
      "file": "wal-000003",
      "i": 42,
      "op": "unlink"
    },
    {
      "bytes": 31,
      "file": "wal-000005",
      "i": 43,
      "op": "append",
      "sectors": [
        0
      ]
    },
    {
      "file": "wal-000005",
      "i": 44,
      "op": "fsync"
    }
  ],
  "verdict": {
    "expected": {
      "k0": null,
      "k1": null,
      "k2": null,
      "k3": "v0-"
    },
    "invariant": "I1 durability",
    "issued": 1,
    "message": "operation 1 was acknowledged as synced, but the state is the one after only 0",
    "recovered": {
      "k0": null,
      "k1": null,
      "k2": null,
      "k3": null
    },
    "synced": 1
  },
  "version": 1
};
