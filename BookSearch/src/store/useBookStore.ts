import {create} from "zustand"



type BookUri = {
    Uri: string | null;
    add: (uri: string | null) => void;
    clear: () => void;
}


export const useBookStore = create<BookUri>((set) => ({
    Uri: " ",
    add: (uri: string | null) => {
       set({Uri : uri})
    },
    clear: () => {
       set({Uri: null})
    }
}))