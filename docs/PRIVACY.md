# Privacy

In plain words: your collection lives in this browser and nowhere else.

- **What is saved:** your profiles (name, region), which cats and forms you ticked, levels, wishlist and notes. Nothing else.
- **Where:** in this browser's storage for this site (IndexedDB, or localStorage if IndexedDB is not available). It is not sent to any server. There is no account, no login and no analytics.
- **What the app downloads:** only its own files, including the unit list `data/units.json`, from the same site. The page's security policy blocks requests to any other site, and a test checks the code for addresses of other sites.
- **Clearing site data deletes your collection.** So does uninstalling the browser or, on some phones, not opening the app for a long time. The app asks the browser to keep its data ("persistent storage"), but the browser decides.
- **Export a backup.** "Export backup" saves a file to your device. That file is the only copy outside the browser. Keep it somewhere safe; import it to restore or to move to another device.
- **Private windows** usually throw site data away when closed. The app shows a red notice if it cannot save at all.
- **Transfer codes:** this tool never asks for your transfer code or confirmation code. Never enter them anywhere, here or on any other site.

The files you export (backup JSON, CSV, `owned.json`) contain only what you entered. Share them only if you want to.
