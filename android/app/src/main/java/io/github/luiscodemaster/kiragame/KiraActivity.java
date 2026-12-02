package io.github.luiscodemaster.kiragame;

import java.io.File;

import org.libsdl.app.SDLActivity;

/* O jogo: o SDL carrega libSDL3.so e libmain.so (o runtime), e o runtime abre libeggoftime_game.so (o código
 * recompilado). A ROM é a cópia que a RomActivity guardou no armazenamento interno do app. */
public class KiraActivity extends SDLActivity {
    static File romFile(android.content.Context c) {
        return new File(c.getFilesDir(), "rom.nds");
    }

    @Override
    protected String[] getLibraries() {
        return new String[] { "SDL3", "main" };
    }

    @Override
    protected String[] getArguments() {
        return new String[] { romFile(this).getAbsolutePath() };
    }
}
