"use client";

import { useEffect, useState } from "react";
import type { ListItem } from "./types";

// Local persistence for shopping lists.
//
// ACCOUNTS: intentionally not implemented yet (per request — "leave that out
// till we are done testing"). Lists live in the browser under a single local
// profile. When accounts land, replace these read/write helpers with API calls
// keyed by the signed-in user; the ListItem shape stays the same.

const KEY = "grocerycompare.lists.v1";

export interface NamedList {
  id: string;
  name: string;
  items: ListItem[];
}

export function useLists(): {
  lists: NamedList[];
  setLists: (l: NamedList[]) => void;
  ready: boolean;
} {
  const [lists, setListsState] = useState<NamedList[]>([]);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) setListsState(JSON.parse(raw));
    } catch {
      /* ignore corrupt storage */
    }
    setReady(true);
  }, []);

  const setLists = (l: NamedList[]) => {
    setListsState(l);
    try {
      localStorage.setItem(KEY, JSON.stringify(l));
    } catch {
      /* ignore quota errors */
    }
  };

  return { lists, setLists, ready };
}

export function newId(): string {
  return Math.random().toString(36).slice(2, 10);
}
