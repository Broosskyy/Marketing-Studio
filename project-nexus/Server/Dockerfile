# Dedicated server. Build from the folder project-nexus, because the rules come from the game's sources:
#   docker build -f Server/Dockerfile -t nexus-server .
#   docker run -it -p 27960:27960/udp -v nexus-data:/data nexus-server
FROM mcr.microsoft.com/dotnet/sdk:8.0 AS build
WORKDIR /src
COPY Unity/Assets/Nexus/Core Unity/Assets/Nexus/Core
COPY Server/NexusServer.csproj Server/Program.cs Server/
RUN dotnet publish Server/NexusServer.csproj -c Release -o /app --self-contained false

FROM mcr.microsoft.com/dotnet/runtime:8.0
RUN useradd --create-home nexus && mkdir /data && chown nexus /data
USER nexus
WORKDIR /app
COPY --from=build /app .
VOLUME /data
EXPOSE 27960/udp
# Ends orderly on "docker stop", accounts are written after every transaction anyway.
STOPSIGNAL SIGTERM
ENTRYPOINT ["dotnet", "nexus-server.dll", "--data", "/data"]
