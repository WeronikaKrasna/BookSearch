import {create} from "zustand"


export default interface Book {
    Author: string []
    Title: string
    PublishedData: string
    ISBN: string
}


type BookUri = {
    Uri: string | null;
    add: (uri: string | null) => void;
    clear: () => void;
    
}

type JsonData = Record<string, unknown>;

type BookDataStore = {
  BookData: JsonData | null;
  wyznaczone: Book[]
  add: (data: JsonData | null) => void;
  clear: () => void;
  add_book:(lista: Book[]) => void;
  clear_books:() => void
};




export const useBookStore = create<BookUri>((set) => ({
    Uri: " ",
    add: (uri: string | null) => {
       set({Uri : uri})
    },
    clear: () => {
       set({Uri: null})
    }
}))

export const useBookDataStore = create<BookDataStore>((set) => ({ 
    BookData: null,
    wyznaczone: [],
    add: (data: JsonData | null) => {
        set({BookData: data})
    },
    clear: () => {
        set(({BookData: null}))
    },
    add_book: (lista: Book[]) => {
        set({wyznaczone: lista})
    },
    clear_books:() => {
        set({wyznaczone:[]})
    }

}))